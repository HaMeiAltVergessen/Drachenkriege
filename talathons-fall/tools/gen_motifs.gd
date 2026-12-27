# Renders the four leitmotifs of MUSIC.md as plain WAV sketches, to upload to Suno as a melody.
#   godot --headless --path . --script res://tools/gen_motifs.gd   -> docs/motifs/*.wav
extends SceneTree

const RATE := 32000
const OUT := "res://docs/motifs/%s.wav"
const NOTES := { "C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11 }

## [voice, seconds per beat, "note beats ...", drone note ("" = none)]; "-" = rest, "b"/"#" after the letter.
const HUM := "D4 1.5 F4 .5 E4 1 D4 1 A3 2 - .5 C4 .5 D4 1 F4 1.5 G4 .5 A4 1 F4 1 E4 3 - 1"
const SUN := "D3 3 F3 1 Eb3 2 D3 2 A2 4 - 1 C3 1 D3 2 F3 3 G3 1 A3 2 F3 2 Eb3 6 D3 2"
const MOTIFS := {
	"lorin_summen": [["hum", 0.62, HUM, ""], ["hum", 0.62, HUM, "D2"]],
	"lorin_zu_schwarzer_sonne": [["hum", 0.62, HUM, ""], ["horn", 0.62, SUN, "D2"]],
	"illya": [["bow", 0.5, "A3 1 E4 2 D4 .5 E4 .5 G4 2 E4 2 - 1 A3 1 E4 2 D4 .5 C4 .5 A3 4 - 1", "A2"]],
	"ardavan": [["pluck", 0.36, "E4 1 F4 1 G#4 1.5 A4 .5 G#4 1 F4 1 E4 2 - 1 B4 1 A4 1 G#4 1 F4 1.5 E4 .5 F4 4 - 1", "E2"]],
}


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute("res://docs/motifs")
	FileAccess.open("res://docs/motifs/.gdignore", FileAccess.WRITE).close()
	for id in MOTIFS:
		var buf := PackedFloat32Array()
		for part in MOTIFS[id]:
			buf.append_array(_render(part))
		_save(buf, OUT % id)
		print("%s %.1f s" % [id, buf.size() / float(RATE)])
	print("GEN_MOTIFS_DONE")
	quit()


static func _freq(n: String) -> float:
	var semi: int = NOTES[n[0]] + (1 if "#" in n else 0) - (1 if "b" in n else 0) + 12 * (int(n[-1]) + 1)
	return 440.0 * pow(2.0, (semi - 69) / 12.0)


func _render(part: Array) -> PackedFloat32Array:
	var words := (part[2] as String).split(" ")
	var beats := 0.0
	for i in range(1, words.size(), 2):
		beats += float(words[i])
	var buf := PackedFloat32Array()
	buf.resize(int((beats * part[1] + 1.2) * RATE))
	var t := 0.0
	for i in range(0, words.size(), 2):
		var secs: float = float(words[i + 1]) * part[1]
		if words[i] != "-":
			_note(buf, part[0], _freq(words[i]), t, secs, 0.5)
		t += secs
	if part[3] != "":
		_note(buf, "drone", _freq(part[3]), 0.0, t, 0.28)
	return buf


func _note(buf: PackedFloat32Array, voice: String, freq: float, start: float, secs: float, gain: float) -> void:
	var partials: Array = { "hum": [1.0, 0.35, 0.10, 0.03], "horn": [1.0, 0.7, 0.5, 0.35, 0.2, 0.1], "bow": [1.0, 0.6, 0.55, 0.3, 0.3, 0.15, 0.1],
		"pluck": [1.0, 0.6, 0.4, 0.25, 0.15, 0.1], "drone": [1.0, 0.5, 0.3, 0.12] }[voice]
	var attack: float = { "hum": 0.09, "horn": 0.18, "bow": 0.07, "pluck": 0.004, "drone": 1.0 }[voice]
	var release: float = 0.9 if voice == "pluck" else 0.25
	var sum := 0.0
	for p in partials:
		sum += p
	var first := int(start * RATE)
	var phase := 0.0
	for i in int((secs + release) * RATE):
		if first + i >= buf.size():
			return
		var t := i / float(RATE)
		var vib := 0.0 if voice in ["pluck", "drone"] else 0.006 * sin(TAU * 5.0 * t) * minf(1.0, t / 0.5)
		phase += TAU * freq * (1.0 + vib) / RATE
		var s := 0.0
		for k in partials.size():
			s += partials[k] * sin(phase * (k + 1)) * (exp(-t * (1.5 + k)) if voice == "pluck" else 1.0)
		buf[first + i] += s / sum * gain * minf(1.0, t / attack) * clampf((secs + release - t) / release, 0.0, 1.0)


func _save(buf: PackedFloat32Array, path: String) -> void:
	var bytes := PackedByteArray()
	bytes.resize(buf.size() * 2)
	for i in buf.size():
		bytes.encode_s16(i * 2, int(clampf(buf[i], -1.0, 1.0) * 32000.0))
	var wav := AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = RATE
	wav.data = bytes
	wav.save_to_wav(ProjectSettings.globalize_path(path))
