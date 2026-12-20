import Foundation; import CoreGraphics; import ImageIO; import UniformTypeIdentifiers
let out = CommandLine.arguments[1]; let files = Array(CommandLine.arguments[2...])
let imgs = files.map { CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath:$0) as CFURL,nil)!,0,nil)! }
let w = imgs[0].width, h = imgs[0].height, cols = 2, rows = (imgs.count+1)/2
let c = CGContext(data:nil,width:w*cols,height:h*rows,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
c.setFillColor(gray: 1, alpha: 1); c.fill(CGRect(x:0,y:0,width:w*cols,height:h*rows))
for (i,img) in imgs.enumerated() { c.draw(img, in: CGRect(x:(i%cols)*w, y:(rows-1-i/cols)*h, width:w, height:h)) }
let d = CGImageDestinationCreateWithURL(URL(fileURLWithPath:out) as CFURL, UTType.jpeg.identifier as CFString,1,nil)!; CGImageDestinationAddImage(d,c.makeImage()!,nil); CGImageDestinationFinalize(d)
