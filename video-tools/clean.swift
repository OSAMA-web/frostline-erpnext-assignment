import AVFoundation; import Accelerate
// usage: clean in out [cutStart-cutEnd ...]
let a = CommandLine.arguments
let f = try AVAudioFile(forReading: URL(fileURLWithPath: a[1]))
let sr = f.processingFormat.sampleRate; let n0 = Int(f.length); let ch = Int(f.processingFormat.channelCount)
let b = AVAudioPCMBuffer(pcmFormat: f.processingFormat, frameCapacity: AVAudioFrameCount(n0))!; try f.read(into: b)
var x = [Float](repeating: 0, count: n0)
for c in 0..<ch { let p = b.floatChannelData![c]; for i in 0..<n0 { x[i] += p[i] / Float(ch) } }
// cuts with 30 ms crossfade
for spec in a.dropFirst(3).reversed() { let p = spec.split(separator:"-").map{Double($0)!}; let s = Int(p[0]*sr), e = Int(p[1]*sr); let xf = Int(0.03*sr)
  for i in 0..<xf { let g = Float(i)/Float(xf); x[s+i] = x[s+i]*(1-g) + x[e+i]*g }
  x.removeSubrange((s+xf)..<(e+xf)) }
var n = x.count
func biquad(_ x: inout [Float], _ b0: Double,_ b1: Double,_ b2: Double,_ a1: Double,_ a2: Double) { var z1 = 0.0, z2 = 0.0; for i in 0..<x.count { let v = Double(x[i]); let y = b0*v + z1; z1 = b1*v - a1*y + z2; z2 = b2*v - a2*y; x[i] = Float(y) } }
func hp(_ fc: Double, _ q: Double) { let w = 2*Double.pi*fc/sr, al = sin(w)/(2*q), c = cos(w), a0 = 1+al; biquad(&x, (1+c)/2/a0, -(1+c)/a0, (1+c)/2/a0, -2*c/a0, (1-al)/a0) }
func peak(_ fc: Double, _ q: Double, _ db: Double) { let A = pow(10, db/40), w = 2*Double.pi*fc/sr, al = sin(w)/(2*q), c = cos(w), a0 = 1+al/A; biquad(&x, (1+al*A)/a0, -2*c/a0, (1-al*A)/a0, -2*c/a0, (1-al/A)/a0) }
func shelfHi(_ fc: Double, _ db: Double) { let A = pow(10, db/40), w = 2*Double.pi*fc/sr, c = cos(w), s = sin(w), al = s/2*sqrt(2.0), sq = 2*sqrt(A)*al
  let a0 = (A+1)-(A-1)*c+sq; biquad(&x, A*((A+1)+(A-1)*c+sq)/a0, -2*A*((A-1)+(A+1)*c)/a0, A*((A+1)+(A-1)*c-sq)/a0, 2*((A-1)-(A+1)*c)/a0, ((A+1)-(A-1)*c-sq)/a0) }
hp(75, 0.707); hp(75, 0.707)
// ---- spectral noise reduction (Wiener-style, smoothed, floor -12 dB) ----
let N = 2048, H = 512, half = N/2, log2n = vDSP_Length(11)
let setup = vDSP_create_fftsetup(log2n, FFTRadix(kFFTRadix2))!
var win = [Float](repeating: 0, count: N); vDSP_hann_window(&win, vDSP_Length(N), Int32(vDSP_HANN_DENORM))
let frames = max(1, (n - N)/H + 1)
var mags = [[Float]](); mags.reserveCapacity(frames)
var specs = [([Float],[Float])]()
var re = [Float](repeating: 0, count: half), im = [Float](repeating: 0, count: half), buf = [Float](repeating: 0, count: N)
for fr in 0..<frames { let o = fr*H; for i in 0..<N { buf[i] = x[o+i]*win[i] }
  re.withUnsafeMutableBufferPointer { rp in im.withUnsafeMutableBufferPointer { ip in var sc = DSPSplitComplex(realp: rp.baseAddress!, imagp: ip.baseAddress!)
    buf.withUnsafeBufferPointer { bp in bp.baseAddress!.withMemoryRebound(to: DSPComplex.self, capacity: half) { vDSP_ctoz($0, 2, &sc, 1, vDSP_Length(half)) } }
    vDSP_fft_zrip(setup, &sc, 1, log2n, FFTDirection(FFT_FORWARD)) } }
  var m = [Float](repeating: 0, count: half); for k in 0..<half { m[k] = sqrt(re[k]*re[k]+im[k]*im[k]) }
  mags.append(m); specs.append((re, im)) }
// noise profile: 15th percentile per bin
var noise = [Float](repeating: 0, count: half)
for k in 0..<half { var col = mags.map { $0[k] }; col.sort(); noise[k] = col[Int(Double(col.count)*0.15)] }
let floorG: Float = 0.25, over: Float = 1.6
var prevG = [Float](repeating: 1, count: half)
var y = [Float](repeating: 0, count: n + N), wsum = [Float](repeating: 0, count: n + N)
for fr in 0..<frames { var (r, i2) = specs[fr]; let m = mags[fr]
  var g = [Float](repeating: 1, count: half)
  for k in 0..<half { let snr = (m[k]*m[k]) / (over*over*noise[k]*noise[k] + 1e-12); var v = snr/(1+snr); v = max(floorG, min(1, v)); g[k] = v }
  var gs = g; for k in 1..<(half-1) { gs[k] = 0.25*g[k-1] + 0.5*g[k] + 0.25*g[k+1] }
  for k in 0..<half { let t = gs[k] > prevG[k] ? Float(0.6) : Float(0.15); prevG[k] = prevG[k] + (gs[k]-prevG[k])*t; r[k] *= prevG[k]; i2[k] *= prevG[k] }
  r.withUnsafeMutableBufferPointer { rp in i2.withUnsafeMutableBufferPointer { ip in var sc = DSPSplitComplex(realp: rp.baseAddress!, imagp: ip.baseAddress!)
    vDSP_fft_zrip(setup, &sc, 1, log2n, FFTDirection(FFT_INVERSE))
    buf.withUnsafeMutableBufferPointer { bp in bp.baseAddress!.withMemoryRebound(to: DSPComplex.self, capacity: half) { vDSP_ztoc(&sc, 1, $0, 2, vDSP_Length(half)) } } } }
  let o = fr*H; for j in 0..<N { y[o+j] += buf[j]*win[j]/Float(2*N); wsum[o+j] += win[j]*win[j] } }
for i in 0..<n { x[i] = wsum[i] > 1e-3 ? y[i]/wsum[i] : 0 }
// ---- tone: reduce mud, add presence and a little air ----
peak(220, 1.0, -2.0); peak(3200, 0.9, 2.5); shelfHi(9000, 2.0); peak(6800, 3.0, -1.5)
// ---- compressor (RMS, 3:1 above -24 dB) ----
var env: Float = 0; let at = Float(exp(-1/(0.012*sr))), rl = Float(exp(-1/(0.15*sr)))
for i in 0..<n { let p = x[i]*x[i]; env = p > env ? at*env + (1-at)*p : rl*env + (1-rl)*p
  let db = 10*log10(env + 1e-10); let over = db + 24; let gdb: Float = over > 0 ? -over*(1-1/3.0) : 0; x[i] *= pow(10, gdb/20) }
// ---- level: voiced RMS to -19 dBFS, then soft peak limit at -1 dBFS ----
let w = Int(0.4*sr); var rms = [Float](); var i = 0; while i + w < n { var e: Float = 0; vDSP_svesq(Array(x[i..<i+w]), 1, &e, vDSP_Length(w)); rms.append(sqrt(e/Float(w))); i += w }
let voiced = rms.sorted().suffix(rms.count/2); let vr = voiced.reduce(0,+)/Float(max(1,voiced.count))
let gain = pow(10, -19/20) / max(vr, 1e-6); let lim: Float = pow(10, -1/20)
var gl: Float = 1; let rel = Float(exp(-1/(0.08*sr)))
for i in 0..<n { let v = abs(x[i]*gain); let need: Float = v > lim ? lim/v : 1; gl = need < gl ? need : rel*gl + (1-rel)*1; gl = min(gl, need == 1 ? gl : need); x[i] = max(-lim, min(lim, x[i]*gain*gl)) }
// write stereo AAC
let outFmt = AVAudioFormat(standardFormatWithSampleRate: sr, channels: 2)!
let ob = AVAudioPCMBuffer(pcmFormat: outFmt, frameCapacity: AVAudioFrameCount(n))!; ob.frameLength = AVAudioFrameCount(n)
for c in 0..<2 { let p = ob.floatChannelData![c]; for i in 0..<n { p[i] = x[i] } }
let out = try AVAudioFile(forWriting: URL(fileURLWithPath: a[2]), settings: [AVFormatIDKey: kAudioFormatMPEG4AAC, AVSampleRateKey: sr, AVNumberOfChannelsKey: 2, AVEncoderBitRateKey: 192000])
try out.write(from: ob); out.close(); print("wrote", a[2], Double(n)/sr, "s gain", gain)
