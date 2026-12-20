import Foundation; import Speech; import AVFoundation
let url = URL(fileURLWithPath: CommandLine.arguments[1])
let sem = DispatchSemaphore(value: 0)
Task {
  do {
    let loc = await SpeechTranscriber.supportedLocale(equivalentTo: Locale(identifier: "en-IN")) ?? Locale(identifier:"en-US")
    print("locale", loc.identifier)
    let tr = SpeechTranscriber(locale: loc, transcriptionOptions: [], reportingOptions: [], attributeOptions: [.audioTimeRange])
    if let req = try await AssetInventory.assetInstallationRequest(supporting: [tr]) { print("installing model"); try await req.downloadAndInstall() }
    let an = SpeechAnalyzer(modules: [tr])
    let f = try AVAudioFile(forReading: url)
    async let done: Void = { for try await r in tr.results {
        let t = r.text; var start = -1.0
        for run in t.runs { if let rng = run.audioTimeRange { start = rng.start.seconds; break } }
        print(String(format: "[%.1f] ", start) + String(t.characters)) } }()
    if let last = try await an.analyzeSequence(from: f) { try await an.finalizeAndFinish(through: last) } else { await an.cancelAndFinishNow() }
    try await done
  } catch { print("ERR", error) }
  sem.signal()
}
sem.wait()
