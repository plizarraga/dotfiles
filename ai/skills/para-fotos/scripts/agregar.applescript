-- Adds photos to an album and creates the album if it is missing.
-- Usage: osascript agregar.applescript <album> <uuid>...
on run argv
	set albumName to item 1 of argv
	tell application "Photos"
		if not (exists album albumName) then make new album named albumName
		set newItems to {}
		repeat with i from 2 to count argv
			set end of newItems to media item id ((item i of argv) & "/L0/001")
		end repeat
		add newItems to album albumName
	end tell
end run
