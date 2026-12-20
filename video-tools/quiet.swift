import AVFoundation
let f = try AVAudioFile(forReading: URL(fileURLWithPath: CommandLine.arguments[1]))
let sr = f.processingFormat.sampleRate; let n = AVAudioFrameCount(f.length)
let b = AVAudioPCMBuffer(pcmFormat: f.processingFormat, frameCapacity: n)!; try f.read(into: b)
let x = b.floatChannelData![0]; let w = Int(sr*0.05)
for a in CommandLine.arguments.dropFirst(2) { let p = a.split(separator:"-").map{Double($0)!}
  var best = 1e9, bt = 0.0; var t = p[0]; while t < p[1] { let s = Int(t*sr); var e = 0.0; for i in s..<min(s+w,Int(n)) { e += Double(x[i]*x[i]) }; if e < best { best = e; bt = t }; t += 0.01 }
  print(a, "quietest at", String(format:"%.2f", bt+0.025), "rms dB", String(format:"%.1f", 10*log10(best/Double(w)+1e-12))) }
