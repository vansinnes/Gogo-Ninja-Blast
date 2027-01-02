class_name StorySetArt
# Made by tools/story/sets.py together with art/StorySet*.png. Change the drawings there.
# Everything is drawn at 2 pixels per unit. Coordinates in the notes are pixels from the named picture's top left.
# CorridorFar, CorridorMid and CorridorNear repeat along x. Feet stand at y=600. CorridorNear belongs in front of him.
# DoorSide is the corridor's end, to lay over the corridor. Its left edge has the far corner; the crest is at (270, 390).
# DoorFrame's opening is clear: put DoorView or the leaves behind it, and DoorLight on its floor, at (0, 600).
# HallBack and HallNear are as wide as each other. Feet stand at y=610. The bowls in HallBack need a Flame each.
# ArmyFar, ArmyMid and ArmyNear go over LoreSky in that order. VowRoof goes at the bottom of VowBack.
const SHEETS: Array[String] = [
	"res://art/StorySetCorridor.png",
	"res://art/StorySetNear.png",
	"res://art/StorySetDoor.png",
	"res://art/StorySetHall.png",
	"res://art/StorySetLore.png",
	"res://art/StorySetBits.png",
]
# Name: sheet, first frame, number of frames side by side, and the pivot from a frame's top left.
const REELS := {
	"CorridorFar": [0, Rect2(2, 2, 2560, 720), 1, Vector2(0, 0)],
	"CorridorMid": [0, Rect2(2, 728, 1280, 720), 1, Vector2(0, 0)],
	"DoorSide": [0, Rect2(1290, 728, 900, 720), 1, Vector2(0, 0)],
	"CorridorNear": [1, Rect2(2, 2, 2560, 720), 1, Vector2(0, 0)],
	"HallNear": [1, Rect2(2, 728, 2560, 720), 1, Vector2(0, 0)],
	"DoorFrame": [2, Rect2(2, 2, 1280, 720), 1, Vector2(0, 0)],
	"DoorView": [2, Rect2(2, 728, 1280, 720), 1, Vector2(0, 0)],
	"DoorLight": [2, Rect2(2, 1454, 1280, 120), 1, Vector2(0, 0)],
	"DoorLeaf": [2, Rect2(1290, 2, 300, 490), 1, Vector2(0, 0)],
	"DoorLeafRight": [2, Rect2(1596, 2, 300, 490), 1, Vector2(0, 0)],
	"DoorBroken": [2, Rect2(1290, 500, 300, 490), 1, Vector2(0, 0)],
	"DoorBrokenRight": [2, Rect2(1596, 500, 300, 490), 1, Vector2(0, 0)],
	"HallBack": [3, Rect2(2, 2, 2560, 720), 1, Vector2(0, 0)],
	"HallNight": [3, Rect2(2, 728, 1280, 720), 1, Vector2(0, 0)],
	"LoreMoon": [4, Rect2(2, 2, 1280, 720), 1, Vector2(0, 0)],
	"LoreSky": [4, Rect2(1290, 2, 1280, 720), 1, Vector2(0, 0)],
	"ArmyFar": [4, Rect2(2, 728, 1280, 720), 1, Vector2(0, 0)],
	"ArmyMid": [4, Rect2(1290, 728, 1280, 720), 1, Vector2(0, 0)],
	"VowBack": [4, Rect2(2, 1454, 1280, 720), 1, Vector2(0, 0)],
	"ArmyNear": [4, Rect2(1290, 1454, 1280, 720), 1, Vector2(0, 0)],
	"VowRoof": [4, Rect2(2, 2180, 1280, 340), 1, Vector2(0, 0)],
	"Leaf": [5, Rect2(0, 0, 100, 100), 3, Vector2(50, 50)],
	"Splinter": [5, Rect2(310, 0, 100, 100), 4, Vector2(50, 50)],
	"Plank": [5, Rect2(10, 110, 180, 120), 3, Vector2(90, 60)],
	"Dust": [5, Rect2(0, 240, 160, 160), 4, Vector2(80, 80)],
	"Glow": [5, Rect2(640, 240, 256, 256), 1, Vector2(128, 128)],
	"Beam": [5, Rect2(900, 240, 120, 320), 1, Vector2(60, 0)],
	"Streak": [5, Rect2(520, 610, 400, 14), 1, Vector2(200, 7)],
	"Spark": [5, Rect2(700, 110, 136, 120), 1, Vector2(68, 60)],
	"Ember": [5, Rect2(850, 140, 60, 60), 1, Vector2(30, 30)],
	"Beads": [5, Rect2(860, 8, 150, 114), 1, Vector2(75, 57)],
	"Bead": [5, Rect2(796, 34, 32, 32), 1, Vector2(16, 16)],
	"Brazier": [5, Rect2(0, 420, 128, 216), 4, Vector2(64, 212)],
	"Flame": [5, Rect2(0, 648, 120, 130), 4, Vector2(60, 116)],
}
const CORRIDOR_FEET := 600.0
const HALL_FEET := 610.0
const DOOR_OPENING := Rect2(340, 110, 600, 490) # In DoorFrame. Each leaf is half as wide.
const WINDOW := Vector2(1830, 236) # The middle of the round window in HallBack.
const WINDOW_RADIUS := 158.0
const FLAMES: Array[Vector2] = [Vector2(400, 475), Vector2(1040, 475), Vector2(1480, 475), Vector2(2290, 475)] # Pivots of the flames in HallBack.
const FLAME_SCALE := 1.25
const MOON_SPOT := Rect2(385, 576, 530, 92) # Moonlight on the floor of HallNight.
const VOW_FEET := 180.0 # In the middle of VowRoof.
