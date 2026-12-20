import AVFoundation; import ImageIO; import UniformTypeIdentifiers
let a=AVURLAsset(url: URL(fileURLWithPath: CommandLine.arguments[1])); let g=AVAssetImageGenerator(asset:a); g.requestedTimeToleranceBefore = .zero; g.requestedTimeToleranceAfter = .zero
for s in CommandLine.arguments[2...] { let t=Double(s)!; let img=try! g.copyCGImage(at: CMTime(seconds:t,preferredTimescale:600), actualTime:nil)
 let u=URL(fileURLWithPath:"still_\(s).png"); let d=CGImageDestinationCreateWithURL(u as CFURL, UTType.png.identifier as CFString,1,nil)!; CGImageDestinationAddImage(d,img,nil); CGImageDestinationFinalize(d) }
print("ok")
