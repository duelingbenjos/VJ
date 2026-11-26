import CoreGraphics
import Foundation
// Prints the ID of the process's main 960-point-wide window (ignores SDL's transient helper windows).
let pid = Int32(CommandLine.arguments[1])!
let list = CGWindowListCopyWindowInfo([.optionAll], kCGNullWindowID) as! [[String: Any]]
for w in list {
    if (w[kCGWindowOwnerPID as String] as? Int32) == pid, let b = w[kCGWindowBounds as String] as? [String: Any],
       let wd = b["Width"] as? Double, wd == 960, let n = w[kCGWindowNumber as String] as? Int {
        print(n); break
    }
}
