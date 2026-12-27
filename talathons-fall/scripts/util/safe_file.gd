# JSON files that survive a crash while writing: the new content goes to a temporary
# file first, the previous version stays as .bak and is read when the main file is broken.
class_name SafeFile


static func exists(path: String) -> bool:
	return FileAccess.file_exists(path) or FileAccess.file_exists(path + ".bak")


static func write_json(path: String, data: Dictionary) -> bool:
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		push_error("Could not open %s for writing." % tmp)
		return false
	f.store_string(JSON.stringify(data, "\t"))
	var err := f.get_error()
	f.close()
	if err != OK:
		push_error("Could not write %s (error %d)." % [tmp, err])
		return false
	# Only a readable file may become the backup: a broken one would replace the good copy.
	if _parse(path) != null:
		_remove(path + ".bak")
		DirAccess.rename_absolute(_abs(path), _abs(path + ".bak"))
	else:
		_remove(path)
	return DirAccess.rename_absolute(_abs(tmp), _abs(path)) == OK


## The parsed dictionary, from the backup if need be; null when neither is readable.
static func read_json(path: String) -> Variant:
	var d = _parse(path)
	return d if d != null else _parse(path + ".bak")


static func delete(path: String) -> void:
	for p in [path, path + ".bak", path + ".tmp"]:
		_remove(p)


static func _parse(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		return null
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) != OK or not json.data is Dictionary:
		return null
	return json.data


static func _remove(path: String) -> void:
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(_abs(path))


static func _abs(path: String) -> String:
	return ProjectSettings.globalize_path(path)
