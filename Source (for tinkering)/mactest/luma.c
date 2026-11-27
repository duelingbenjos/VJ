// Flash meter for the rig's projectM copy: glcheck.c (shader checks and FRAME1) plus, before every buffer swap, the
// finished frame read back and its mean relative luminance printed with a timestamp (seconds since the app started):
//   LUMA <s> <mean relative luminance, % of white>
// Every 4th pixel, sRGB decoded to linear light, 0.2126 R + 0.7152 G + 0.0722 B, as a percentage of full white. That
// is the quantity the WCAG flash definition is written in. flashcount.py turns the series into flashes per second,
// counting from FRAME1 (the preset's first frame). Load this or glcheck.dylib, never both.
#define BC_LUMA 1
#include "glcheck.c"
