## Tools

- Bash scripts: tell "missing" from "failed". Test with `if [ -e … ]` before reading or comparing (`cmp` returns an error for a missing file, not "different"), and leave errors visible, without `2>/dev/null`, when a conclusion depends on the command. Read part of a file with the read tool and an offset: on macOS, `wc -l` pads its number with spaces and breaks `tail -n +$n`.
