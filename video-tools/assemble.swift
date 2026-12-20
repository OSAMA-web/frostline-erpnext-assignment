import AVFoundation
let a = CommandLine.arguments; let out = URL(fileURLWithPath: a[1])
let intro = AVURLAsset(url: URL(fileURLWithPath: a[2])), introA = AVURLAsset(url: URL(fileURLWithPath: a[3])), voice = AVURLAsset(url: URL(fileURLWithPath: a[4]))
let clips = a[5...].map { AVURLAsset(url: URL(fileURLWithPath: $0)) }
let sem = DispatchSemaphore(value: 0)
Task { do {
  let comp = AVMutableComposition()
  let vt = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!
  let at = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)!
  let iD = try await intro.load(.duration)
  try vt.insertTimeRange(CMTimeRange(start: .zero, duration: iD), of: try await intro.loadTracks(withMediaType: .video)[0], at: .zero)
  let iaD = min(iD, try await introA.load(.duration))
  try at.insertTimeRange(CMTimeRange(start: .zero, duration: iaD), of: try await introA.loadTracks(withMediaType: .audio)[0], at: .zero)
  var cur = iD
  for c in clips { let d = try await c.load(.duration); try vt.insertTimeRange(CMTimeRange(start: .zero, duration: d), of: try await c.loadTracks(withMediaType: .video)[0], at: cur); cur = cur + d }
  let vD = try await voice.load(.duration)
  try at.insertTimeRange(CMTimeRange(start: .zero, duration: min(vD, cur - iD)), of: try await voice.loadTracks(withMediaType: .audio)[0], at: iD)
  print("video end", cur.seconds, "voice", vD.seconds)
  let vc = AVMutableVideoComposition(); vc.renderSize = CGSize(width: 1920, height: 1080); vc.frameDuration = CMTime(value: 1, timescale: 30); vc.colorPrimaries = AVVideoColorPrimaries_ITU_R_709_2; vc.colorTransferFunction = AVVideoTransferFunction_ITU_R_709_2; vc.colorYCbCrMatrix = AVVideoYCbCrMatrix_ITU_R_709_2
  let ins = AVMutableVideoCompositionInstruction(); ins.timeRange = CMTimeRange(start: .zero, duration: cur)
  ins.layerInstructions = [AVMutableVideoCompositionLayerInstruction(assetTrack: vt)]; vc.instructions = [ins]
  try? FileManager.default.removeItem(at: out)
  let ex = AVAssetExportSession(asset: comp, presetName: AVAssetExportPreset1920x1080)!
  ex.videoComposition = vc
  try await ex.export(to: out, as: .mp4); print("done")
} catch { print("ERR", error) }; sem.signal() }
sem.wait()
