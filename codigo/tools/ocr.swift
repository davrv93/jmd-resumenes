// OCR con Vision de macOS (español + inglés). Imprime una línea por texto reconocido:
//   <archivo>\t<confianza>\t<x>,<y>,<w>,<h> (píxeles, origen arriba-izquierda)\t<texto>
// Compilar una vez:  swiftc -O tools/ocr.swift -o tools/ocr
// Uso:               tools/ocr cuadro1.png [cuadro2.png ...]
import Foundation
import Vision
import AppKit

for ruta in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: ruta),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        FileHandle.standardError.write("no se pudo abrir \(ruta)\n".data(using: .utf8)!)
        continue
    }
    let W = Double(cg.width), H = Double(cg.height)
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["es-ES", "en-US"]
    req.usesLanguageCorrection = false
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    for o in (req.results ?? []) {
        guard let c = o.topCandidates(1).first else { continue }
        let b = o.boundingBox
        let x = Int(b.minX * W), y = Int((1 - b.maxY) * H), w = Int(b.width * W), h = Int(b.height * H)
        print("\(ruta)\t\(String(format: "%.2f", c.confidence))\t\(x),\(y),\(w),\(h)\t\(c.string)")
    }
}
