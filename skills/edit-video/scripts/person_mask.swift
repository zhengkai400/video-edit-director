// macOS 12+: swiftc -O person_mask.swift -o person_mask
// person_mask WIDTH HEIGHT < frames.rgb > masks.gray
// Packed RGB24 -> packed single-channel 8-bit masks, row zero at the top.
// Use a separate process per shot to reset Vision's temporal state.
import Foundation
import Vision
import Accelerate

struct Failure: Error, CustomStringConvertible {
    let description: String
    init(_ message: String) { description = message }
}

func log(_ message: String) {
    FileHandle.standardError.write(Data((message + "\n").utf8))
}

func nextFrame(_ n: Int) throws -> Data? {
    var data = Data()
    data.reserveCapacity(n)
    while data.count < n {
        guard let part = try FileHandle.standardInput.read(upToCount: n - data.count),
              !part.isEmpty else {
            if data.isEmpty { return nil }
            throw Failure("Incomplete RGB frame: \(data.count) of \(n) bytes")
        }
        data.append(part)
    }
    return data
}

@available(macOS 12, *)
func process(_ width: Int, _ height: Int) throws {
    let request = VNGeneratePersonSegmentationRequest()
    request.qualityLevel = .accurate
    request.outputPixelFormat = kCVPixelFormatType_OneComponent8
    let sequence = VNSequenceRequestHandler()
    let space = CGColorSpaceCreateDeviceRGB()
    var count = 0
    while let data = try nextFrame(width * height * 3) {
        try autoreleasepool {
            guard let provider = CGDataProvider(data: data as CFData),
                  let frame = CGImage(width: width, height: height, bitsPerComponent: 8,
                       bitsPerPixel: 24, bytesPerRow: width * 3, space: space,
                       bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue),
                       provider: provider, decode: nil, shouldInterpolate: false, intent: .defaultIntent)
            else { throw Failure("Cannot create RGB image at frame \(count)") }
            try sequence.perform([request], on: frame, orientation: .up)
            guard let mask = request.results?.first?.pixelBuffer,
                  CVPixelBufferGetPixelFormatType(mask) == kCVPixelFormatType_OneComponent8,
                  CVPixelBufferLockBaseAddress(mask, .readOnly) == kCVReturnSuccess
            else { throw Failure("Missing or unreadable mask at frame \(count)") }
            defer { CVPixelBufferUnlockBaseAddress(mask, .readOnly) }
            guard let base = CVPixelBufferGetBaseAddress(mask) else { throw Failure("Missing mask storage") }
            let w = CVPixelBufferGetWidth(mask), h = CVPixelBufferGetHeight(mask)
            let stride = CVPixelBufferGetBytesPerRow(mask)
            if count == 0 { log("Vision \(w)x\(h) -> gray8 \(width)x\(height)") }
            var output = Data(count: width * height)
            try output.withUnsafeMutableBytes { (bytes: UnsafeMutableRawBufferPointer) in
                guard let dst = bytes.baseAddress else { throw Failure("Empty destination") }
                if w == width && h == height {
                    for row in 0..<h {
                        memcpy(dst + row * width, base + row * stride, width)
                    }
                } else {
                    var src = vImage_Buffer(data: base, height: vImagePixelCount(h),
                                           width: vImagePixelCount(w), rowBytes: stride)
                    var target = vImage_Buffer(data: dst, height: vImagePixelCount(height),
                                              width: vImagePixelCount(width), rowBytes: width)
                    let status = vImageScale_Planar8(&src, &target, nil, vImage_Flags(kvImageHighQualityResampling))
                    if status != kvImageNoError { throw Failure("Scaling failed: \(status)") }
                }
            }
            try FileHandle.standardOutput.write(contentsOf: output)
        }
        count += 1
        if count % 30 == 0 { log("Masks: \(count)") }
    }
    log("Done: \(count) masks")
}

do {
    guard CommandLine.arguments.count == 3, let w = Int(CommandLine.arguments[1]),
          let h = Int(CommandLine.arguments[2]), w > 0, h > 0, w <= 16384, h <= 16384,
          w * h <= 67108864 else { throw Failure("Usage: person_mask WIDTH HEIGHT") }
    if #available(macOS 12, *) { try process(w,h) }
    else { throw Failure("Vision person segmentation requires macOS 12 or later") }
} catch {
    log("person_mask: \(error)")
    exit(1)
}
