// Moves the photos of one album to "Eliminado", only if the album holds exactly the listed ones.
// AppleScript cannot delete photos. macOS may ask on screen for confirmation.
// Usage: swift borrar.swift <album> <tsv with the uuid in the first column>
import Foundation
import Photos

func stop(_ message: String) -> Never {
    FileHandle.standardError.write((message + "\n").data(using: .utf8)!)
    exit(1)
}

guard CommandLine.arguments.count == 3,
      let text = try? String(contentsOfFile: CommandLine.arguments[2], encoding: .utf8)
else { stop("uso: borrar.swift <álbum> <tsv>") }
let title = CommandLine.arguments[1].precomposedStringWithCanonicalMapping
let listed = Set(text.split(separator: "\n").map { String($0.split(separator: "\t")[0]) + "/L0/001" })

var inAlbum = Set<String>()
PHAssetCollection.fetchAssetCollections(with: .album, subtype: .albumRegular, options: nil)
    .enumerateObjects { album, _, _ in
        guard album.localizedTitle?.precomposedStringWithCanonicalMapping == title else { return }
        PHAsset.fetchAssets(in: album, options: nil).enumerateObjects { asset, _, _ in
            inAlbum.insert(asset.localIdentifier)
        }
    }
let assets = PHAsset.fetchAssets(withLocalIdentifiers: Array(listed), options: nil)
guard !listed.isEmpty, inAlbum == listed, assets.count == listed.count else {
    stop("no coincide: lista \(listed.count), en el álbum \(inAlbum.count), encontradas \(assets.count)")
}
do {
    try PHPhotoLibrary.shared().performChangesAndWait { PHAssetChangeRequest.deleteAssets(assets) }
} catch {
    stop("Fotos no borró: \(error.localizedDescription)")
}
