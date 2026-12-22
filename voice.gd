extends Node
const NameVoice := preload("res://name_voice.gd")
## Arabic match commentator: res://voice_<key>.mp3, then the player's name.

var _player := AudioStreamPlayer.new()
var _queue: Array = []


func _ready() -> void:
	add_to_group("commentator")
	_player.bus = &"Voice"
	add_child(_player)
	_player.finished.connect(_next)


# الأسماء من names.txt (سطر لكل اسم)، بنفس ترتيب make_names.py
static var NAMES: Array = _load_names()


static func _load_names() -> Array:
	var out: Array = []
	for line in FileAccess.get_file_as_string("res://names.txt").split("\n"):
		var n := line.replace(char(0xFEFF), "").strip_edges()
		if n != "" and not n.begins_with("#") and not out.has(n):
			out.append(n)
	return out


static func bundled(n: String) -> String:
	var i := NAMES.find(n)
	var p := "res://voice_name_%d.mp3" % i
	return p if i >= 0 and ResourceLoader.exists(p) else ""


func say(key: String, who := "", delay := 0.0) -> void:
	if delay > 0.0:
		await get_tree().create_timer(delay).timeout
	if not G.sound:
		return
	stop()
	_queue = ["res://voice_%s.mp3" % key]
	if who != "":
		var p := bundled(who)
		_queue.append(p if p != "" else NameVoice.path(who))
	_next()


func is_speaking() -> bool:
	return _player.playing and _player.can_process()


func stop() -> void:
	_queue.clear()
	_player.stop()


func _next() -> void:
	if _queue.is_empty():
		return
	var item: String = _queue.pop_front()
	_player.volume_db = 0.0 if item.begins_with("res://") else 4.0
	if item.begins_with("res://"):
		if ResourceLoader.exists(item):
			_player.stream = load(item)
			_player.play()
	elif FileAccess.file_exists(item):
		var mp3 := AudioStreamMP3.new()
		mp3.data = FileAccess.get_file_as_bytes(item)
		_player.stream = mp3
		_player.play()
