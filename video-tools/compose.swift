// Composes recorded browser frames into a 1920x1080 30fps H.264 MP4 inside a macOS-style browser window.
// usage: compose <framesDir> <out.mp4> <durationSeconds>
import Foundation
import AVFoundation
import CoreGraphics
import CoreText
import ImageIO

struct Frame: Decodable { let t: Double; let f: String }
struct UrlMark: Decodable { let t: Double; let url: String }
struct Index: Decodable { let duration: Double; let frames: [Frame]; let urls: [UrlMark]; let W: Int; let H: Int }

let args = CommandLine.arguments
let dir = URL(fileURLWithPath: args[1])
let outURL = URL(fileURLWithPath: args[2])
let target = Double(args[3])!
let SCALE = Double(ProcessInfo.processInfo.environment["SCALE"] ?? "1")!
let idx0 = try JSONDecoder().decode(Index.self, from: Data(contentsOf: dir.appendingPathComponent("index.json")))
let idx = Index(duration: idx0.duration*SCALE, frames: idx0.frames.map { Frame(t: $0.t*SCALE, f: $0.f) }, urls: idx0.urls.map { UrlMark(t: $0.t*SCALE, url: $0.url) }, W: idx0.W, H: idx0.H)

let OW = 1920, OH = 1080, FPS: Int32 = 30
let pageW = CGFloat(idx.W), pageH = CGFloat(idx.H)
let barH: CGFloat = 52
let winW = pageW, winH = pageH + barH
let winX = (CGFloat(OW) - winW) / 2, winY = (CGFloat(OH) - winH) / 2   // top-left coords
let radius: CGFloat = 12

try? FileManager.default.removeItem(at: outURL)
let writer = try AVAssetWriter(outputURL: outURL, fileType: .mp4)
let settings: [String: Any] = [
  AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: OW, AVVideoHeightKey: OH,
  AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 9_000_000, AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel, AVVideoMaxKeyFrameIntervalKey: 60],
]
let input = AVAssetWriterInput(mediaType: .video, outputSettings: settings)
input.expectsMediaDataInRealTime = false
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
  kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: OW, kCVPixelBufferHeightKey as String: OH,
])
writer.add(input)
writer.startWriting()
writer.startSession(atSourceTime: .zero)

let cs = CGColorSpace(name: CGColorSpace.sRGB)!
func rgb(_ r: CGFloat, _ g: CGFloat, _ b: CGFloat, _ a: CGFloat = 1) -> CGColor { CGColor(colorSpace: cs, components: [r/255, g/255, b/255, a])! }

// Pre-render static background + window chrome (without URL text) once.
func makeContext() -> CGContext {
  CGContext(data: nil, width: OW, height: OH, bitsPerComponent: 8, bytesPerRow: 0, space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
}
// CG uses bottom-left origin; helper to convert top-left rects
func R(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat) -> CGRect { CGRect(x: x, y: CGFloat(OH) - y - h, width: w, height: h) }

let bg: CGImage = {
  let c = makeContext()
  let grad = CGGradient(colorsSpace: cs, colors: [rgb(214, 226, 245), rgb(236, 226, 244), rgb(248, 234, 226)] as CFArray, locations: [0, 0.55, 1])!
  c.drawLinearGradient(grad, start: CGPoint(x: 0, y: CGFloat(OH)), end: CGPoint(x: CGFloat(OW), y: 0), options: [])
  let win = R(winX, winY, winW, winH)
  let path = CGPath(roundedRect: win, cornerWidth: radius, cornerHeight: radius, transform: nil)
  c.saveGState()
  c.setShadow(offset: CGSize(width: 0, height: -18), blur: 50, color: rgb(0, 0, 0, 0.28))
  c.addPath(path); c.setFillColor(rgb(255, 255, 255)); c.fillPath()
  c.restoreGState()
  // title bar
  c.saveGState(); c.addPath(path); c.clip()
  c.setFillColor(rgb(246, 246, 247)); c.fill(R(winX, winY, winW, barH))
  c.setFillColor(rgb(222, 222, 224)); c.fill(R(winX, winY + barH - 1, winW, 1))
  c.restoreGState()
  // traffic lights
  let lights = [rgb(255, 95, 87), rgb(254, 188, 46), rgb(40, 200, 64)]
  for (i, col) in lights.enumerated() {
    c.setFillColor(col); c.fillEllipse(in: R(winX + 20 + CGFloat(i) * 20, winY + barH / 2 - 6, 12, 12))
  }
  // nav arrows
  c.setStrokeColor(rgb(150, 150, 155)); c.setLineWidth(2); c.setLineCap(.round); c.setLineJoin(.round)
  for (i, dirx) in [1.0, -1.0].enumerated() {
    let cx = winX + 110 + CGFloat(i) * 30, cy = winY + barH / 2
    c.move(to: CGPoint(x: cx + 4 * dirx, y: CGFloat(OH) - (cy - 6)))
    c.addLine(to: CGPoint(x: cx - 4 * dirx, y: CGFloat(OH) - cy))
    c.addLine(to: CGPoint(x: cx + 4 * dirx, y: CGFloat(OH) - (cy + 6)))
    c.strokePath()
  }
  // url pill
  let pill = R(winX + winW / 2 - 300, winY + 11, 600, 30)
  c.addPath(CGPath(roundedRect: pill, cornerWidth: 9, cornerHeight: 9, transform: nil)); c.setFillColor(rgb(232, 232, 235)); c.fillPath()
  return c.makeImage()!
}()

func textLine(_ s: String, size: CGFloat, color: CGColor) -> CTLine {
  let font = CTFontCreateWithName("SF Pro Text" as CFString, size, nil)
  let attrs: [NSAttributedString.Key: Any] = [NSAttributedString.Key(kCTFontAttributeName as String): font, NSAttributedString.Key(kCTForegroundColorAttributeName as String): color]
  return CTLineCreateWithAttributedString(NSAttributedString(string: s, attributes: attrs))
}

var imgCache: (String, CGImage)? = nil
func loadImage(_ name: String) -> CGImage {
  if let c = imgCache, c.0 == name { return c.1 }
  let src = CGImageSourceCreateWithURL(dir.appendingPathComponent(name) as CFURL, nil)!
  let img = CGImageSourceCreateImageAtIndex(src, 0, nil)!
  imgCache = (name, img); return img
}
func urlAt(_ t: Double) -> String {
  var u = idx.urls.first?.url ?? ""
  for m in idx.urls where m.t <= t { u = m.url }
  if let q = u.firstIndex(of: "?") { u = String(u[..<q]) }
  return (u.removingPercentEncoding ?? u).replacingOccurrences(of: "http://", with: "").replacingOccurrences(of: "https://", with: "")
}

let total = Int(target * Double(FPS))
var fi = 0
for n in 0..<total {
  let t = Double(n) / Double(FPS)
  while fi + 1 < idx.frames.count && idx.frames[fi + 1].t <= t { fi += 1 }
  while !input.isReadyForMoreMediaData { usleep(2000) }
  var pb: CVPixelBuffer? = nil
  CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &pb)
  guard let buf = pb else { fatalError("no buffer") }
  CVPixelBufferLockBaseAddress(buf, [])
  let c = CGContext(data: CVPixelBufferGetBaseAddress(buf), width: OW, height: OH, bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(buf), space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
  c.interpolationQuality = .high
  c.draw(bg, in: CGRect(x: 0, y: 0, width: OW, height: OH))
  // page content clipped to window bottom corners
  let content = R(winX, winY + barH, pageW, pageH)
  c.saveGState()
  c.addPath(CGPath(roundedRect: R(winX, winY, winW, winH), cornerWidth: radius, cornerHeight: radius, transform: nil)); c.clip()
  c.draw(loadImage(idx.frames[fi].f), in: content)
  c.restoreGState()
  // url text with lock-free "i" glyph
  let line = textLine(urlAt(t), size: 14, color: rgb(60, 60, 67))
  let wdt = CTLineGetTypographicBounds(line, nil, nil, nil)
  c.textPosition = CGPoint(x: winX + winW / 2 - CGFloat(wdt) / 2, y: CGFloat(OH) - (winY + 11 + 20))
  CTLineDraw(line, c)
  CVPixelBufferUnlockBaseAddress(buf, [])
  adaptor.append(buf, withPresentationTime: CMTime(value: CMTimeValue(n), timescale: FPS))
}
input.markAsFinished()
let sem = DispatchSemaphore(value: 0)
writer.finishWriting { sem.signal() }
sem.wait()
print("wrote \(outURL.path) frames=\(total) status=\(writer.status.rawValue) err=\(String(describing: writer.error))")
