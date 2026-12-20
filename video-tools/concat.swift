import AVFoundation
let out = URL(fileURLWithPath: CommandLine.arguments[1]); let ins = CommandLine.arguments[2...].map { URL(fileURLWithPath: $0) }
let comp = AVMutableComposition(); let track = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid)!
let sem = DispatchSemaphore(value: 0)
Task {
  var cursor = CMTime.zero
  for u in ins { let a = AVURLAsset(url: u); let d = try await a.load(.duration); let t = try await a.loadTracks(withMediaType: .video).first!
    try track.insertTimeRange(CMTimeRange(start: .zero, duration: d), of: t, at: cursor); print(u.lastPathComponent, "at", String(format: "%.1f", cursor.seconds)); cursor = cursor + d }
  try? FileManager.default.removeItem(at: out)
  let ex = AVAssetExportSession(asset: comp, presetName: AVAssetExportPresetPassthrough)!
  try await ex.export(to: out, as: .mp4)
  print("total", cursor.seconds); sem.signal()
}
sem.wait()
