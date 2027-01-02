// Keep only the test process's visibility. Never record window titles or pixels.
import CoreGraphics
import Foundation

guard CommandLine.arguments.count == 2, let pid = Int(CommandLine.arguments[1]), pid > 1,
      let windows = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements],
                                               kCGNullWindowID) as? [[String: Any]] else { exit(2) }

for item in windows where item[kCGWindowOwnerPID as String] as? Int == pid {
    guard item[kCGWindowLayer as String] as? Int == 0,
          let bounds = item[kCGWindowBounds as String] as? [String: Any],
          let width = bounds["Width"] as? Int, let height = bounds["Height"] as? Int,
          width >= 480, height >= 320 else { continue }
    exit(0)
}
exit(1)
