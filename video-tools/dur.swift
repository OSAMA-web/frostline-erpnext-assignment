import AVFoundation
let a=AVURLAsset(url: URL(fileURLWithPath: CommandLine.arguments[1]))
let s = DispatchSemaphore(value:0)
Task { let d = try await a.load(.duration); let t = try await a.loadTracks(withMediaType:.video).first!; let sz = try await t.load(.naturalSize); let fr = try await t.load(.nominalFrameRate); print("duration", d.seconds, "size", sz, "fps", fr); s.signal() }
s.wait()
