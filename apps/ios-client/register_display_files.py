"""Register PiuLink display-selection sources in the generated Xcode project.

Called from prepare.py after display-selection.patch is applied. Uses substring
anchors instead of a diff so CRLF/LF differences cannot break registration.
"""
import sys
from pathlib import Path


def insert_once(text: str, anchor: str, addition: str) -> str:
    count = text.count(anchor)
    if count != 1:
        raise ValueError(f"Expected exactly one anchor {anchor!r}, found {count}")
    return text.replace(anchor, anchor + addition)


def main() -> None:
    checkout = Path(sys.argv[1])
    pbxproj = checkout / "Moonlight.xcodeproj" / "project.pbxproj"
    text = pbxproj.read_text()

    ids = {
        "client_m": "A1B2C3D40000000000000001",
        "client_h": "A1B2C3D40000000000000002",
        "picker_m": "A1B2C3D40000000000000003",
        "picker_h": "A1B2C3D40000000000000004",
    }
    build = {
        "client_m": "A1B2C3D40000000000000011",
        "picker_m": "A1B2C3D40000000000000012",
    }
    group = "A1B2C3D40000000000000020"

    # Skip if already registered (idempotent).
    if build["client_m"] in text:
        print("PiuLink display files already registered")
        return

    text = insert_once(
        text,
        "/* Begin PBXBuildFile section */\n",
        f"\t\t{build['client_m']} /* PLDisplayClient.m in Sources */ = {{isa = PBXBuildFile; fileRef = {ids['client_m']} /* PLDisplayClient.m */; }};\n"
        f"\t\t{build['picker_m']} /* PLDisplayPicker.m in Sources */ = {{isa = PBXBuildFile; fileRef = {ids['picker_m']} /* PLDisplayPicker.m */; }};\n",
    )
    text = insert_once(
        text,
        "/* Begin PBXFileReference section */\n",
        f"\t\t{ids['client_m']} /* PLDisplayClient.m */ = {{isa = PBXFileReference; lastKnownFileType = sourcecode.c.objc; path = PLDisplayClient.m; sourceTree = \"<group>\"; }};\n"
        f"\t\t{ids['client_h']} /* PLDisplayClient.h */ = {{isa = PBXFileReference; lastKnownFileType = sourcecode.c.h; path = PLDisplayClient.h; sourceTree = \"<group>\"; }};\n"
        f"\t\t{ids['picker_m']} /* PLDisplayPicker.m */ = {{isa = PBXFileReference; lastKnownFileType = sourcecode.c.objc; path = PLDisplayPicker.m; sourceTree = \"<group>\"; }};\n"
        f"\t\t{ids['picker_h']} /* PLDisplayPicker.h */ = {{isa = PBXFileReference; lastKnownFileType = sourcecode.c.h; path = PLDisplayPicker.h; sourceTree = \"<group>\"; }};\n",
    )
    text = insert_once(
        text,
        "\t\tFB89462319F646E200339C8A /* ViewControllers */,\n",
        f"\t\t{group} /* PiuLinkDisplay */,\n",
    )
    group_def = (
        f"\t\t{group} /* PiuLinkDisplay */ = {{\n"
        "\t\t\tisa = PBXGroup;\n"
        "\t\t\tchildren = (\n"
        f"\t\t\t\t{ids['client_h']} /* PLDisplayClient.h */,\n"
        f"\t\t\t\t{ids['client_m']} /* PLDisplayClient.m */,\n"
        f"\t\t\t\t{ids['picker_h']} /* PLDisplayPicker.h */,\n"
        f"\t\t\t\t{ids['picker_m']} /* PLDisplayPicker.m */,\n"
        "\t\t\t);\n"
        "\t\t\tpath = PiuLinkDisplay;\n"
        '\t\t\tsourceTree = "<group>";\n'
        "\t\t};\n"
    )
    text = insert_once(
        text,
        "\t\tFB89462319F646E200339C8A /* ViewControllers */ = {\n",
        group_def,
    )
    # PLUpdate.m appears in PBXBuildFile and in the iOS target's Sources phase.
    # Anchor on the indented Sources-phase occurrence only.
    text = insert_once(
        text,
        "\t\t\t\t504C55504454000000000001 /* PLUpdate.m in Sources */,\n",
        f"\t\t\t\t{build['client_m']} /* PLDisplayClient.m in Sources */,\n"
        f"\t\t\t\t{build['picker_m']} /* PLDisplayPicker.m in Sources */,\n",
    )

    pbxproj.write_text(text)
    print("PiuLink display files registered in Xcode project")


if __name__ == "__main__":
    main()
