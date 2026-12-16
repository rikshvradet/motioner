// Textigenkänning med macOS inbyggda Vision (svenska). Används av las_protokoll.py för inskannade protokoll.
// Användning: swift scripts/ocr.swift sida1.png sida2.png ...  -> text per bild, sidorna åtskilda av \f
import Foundation
import Vision

for (i, sokvag) in CommandLine.arguments.dropFirst().enumerated() {
    let begaran = VNRecognizeTextRequest()
    begaran.recognitionLevel = .accurate
    begaran.recognitionLanguages = ["sv-SE"]
    begaran.usesLanguageCorrection = true
    try VNImageRequestHandler(url: URL(fileURLWithPath: sokvag)).perform([begaran])
    // Vision räknar y nerifrån: sortera uppifrån och ned, sedan vänster till höger.
    let rader = (begaran.results ?? []).sorted {
        abs($0.boundingBox.midY - $1.boundingBox.midY) > 0.005 ? $0.boundingBox.midY > $1.boundingBox.midY
                                                              : $0.boundingBox.minX < $1.boundingBox.minX
    }
    if i > 0 { print("\u{0C}") }
    for r in rader { print(r.topCandidates(1).first?.string ?? "") }
}
