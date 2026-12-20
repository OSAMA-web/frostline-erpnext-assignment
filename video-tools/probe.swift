import AVFoundation
let s=DispatchSemaphore(value:0)
Task{ for p in CommandLine.arguments.dropFirst(){ let a=AVURLAsset(url:URL(fileURLWithPath:p)); let d=try await a.load(.duration); print(p,"dur",d.seconds)
 for t in try await a.load(.tracks){ let m=t.mediaType.rawValue; var info=""; if t.mediaType == .video { let sz=try await t.load(.naturalSize); let tr=try await t.load(.preferredTransform); let fr=try await t.load(.nominalFrameRate); info="\(sz) fps \(fr) transform \(tr)" } else if t.mediaType == .audio { let fd=try await t.load(.formatDescriptions); if let f=fd.first, let asbd=CMAudioFormatDescriptionGetStreamBasicDescription(f){ info="sr \(asbd.pointee.mSampleRate) ch \(asbd.pointee.mChannelsPerFrame)" } }
 print("  ",m,info) } }; s.signal() }; s.wait()
