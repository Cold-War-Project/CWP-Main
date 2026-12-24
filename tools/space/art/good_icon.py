"""Draws the goods icon of Advanced Materials: a titanium bar and a carbon-fibre tube.  python3 good_icon.py out.png"""
import sys

import numpy as np
from PIL import Image, ImageFilter

N, S = 256, 4
M = N * S
yy, xx = np.mgrid[0:M, 0:M] / S


def rod(ax, ay, bx, by, r, look):
	"""One round bar from a (near end) to b, lit from above. Returns colour and mask."""
	dx, dy = bx - ax, by - ay
	length = np.hypot(dx, dy)
	ux, uy = dx / length, dy / length
	along = (xx - ax) * ux + (yy - ay) * uy
	across = (xx - ax) * -uy + (yy - ay) * ux
	squash = 0.42
	bulge = np.sqrt(np.clip(1 - (across / r) ** 2, 0, 1)) * r * squash
	face = (along / (r * squash)) ** 2 + (across / r) ** 2 <= 1
	body = (np.abs(across) <= r) & (along >= -bulge) & (along <= length + bulge)
	angle = np.arcsin(np.clip(across / r, -1, 1))
	light = np.clip(np.cos(angle - 0.55), 0, 1)
	shine = np.clip(np.cos(angle - 0.55), 0, 1) ** 40
	colour = look(along, angle, light, shine, r)
	return colour, body, face, along, across, squash


def titanium(along, angle, light, shine, r):
	grain = 0.03 * np.sin(along * 2.1 + 3 * np.sin(angle * 9)) + 0.02 * np.sin(along * 5.3)
	v = 0.20 + 0.52 * light + 0.42 * shine + grain
	return np.stack([v * 0.93, v * 0.97, v * 1.08], -1)


def carbon(along, angle, light, shine, r):
	step = 11.0
	a, b = along / step, angle * r / step
	warp = np.floor(a) + np.floor(b)
	over = (warp % 4) < 2
	fibre = np.where(over, 0.55 + 0.45 * np.sin((a % 1) * np.pi), 0.40 + 0.35 * np.sin((b % 1) * np.pi))
	v = 0.035 + 0.30 * light * fibre * np.where(over, 1.0, 0.55) + 0.55 * shine * (0.5 + 0.5 * fibre)
	return np.stack([v * 0.92, v * 0.98, v * 1.06], -1)


def main(out):
	rgb = np.zeros((M, M, 3))
	alpha = np.zeros((M, M))
	for ends, r, look, hollow in (((62, 122, 172, 46), 30, titanium, False), ((92, 192, 216, 104), 38, carbon, True)):
		colour, body, face, along, across, squash = rod(*ends, r, look)
		# The bar behind lies in the shadow of the tube.
		rgb[body] = colour[body]
		alpha[body] = 1
		if hollow:
			inner = (along / (r * squash * 0.74)) ** 2 + (across / (r * 0.80)) ** 2
			rgb[face] = (0.30, 0.32, 0.35)
			deep = inner <= 1
			v = np.clip(0.03 + 0.10 * (across / r + 0.4), 0.015, 0.2)
			rgb[deep] = np.stack([v, v * 1.05, v * 1.15], -1)[deep]
		else:
			rings = 0.60 + 0.05 * np.sin(np.sqrt((along / squash) ** 2 + across ** 2) * 1.5)
			rgb[face] = np.stack([rings * 0.95, rings, rings * 1.09], -1)[face]
	pic = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), alpha]) * 255).astype("uint8"), "RGBA").resize((N, N), Image.LANCZOS)
	mask = pic.getchannel("A")
	glow = Image.new("RGBA", (N, N), (205, 215, 222, 0))
	glow.putalpha(mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.55)))
	glow.alpha_composite(pic)
	glow.save(out)


main(sys.argv[1])
