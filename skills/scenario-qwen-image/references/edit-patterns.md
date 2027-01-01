# Multiangle, Layered, and edit patterns

Practitioners showed the marks, canvas, sheet, and pose patterns on an earlier version of Qwen
Image: check the first output.

## Multiangle

`horizontalAngle`: 0 is the front, 90 the right side, 180 the back, 270 the left. `verticalAngle`
runs from -30 (low angle) to 90 (top down), `zoom` from 0 (wide) to 10 (close). At authoring time, a
45 degree view at zoom 3 of a room still came back usable. Hidden sides are invented. Its guidance
field is `guidanceScale`, not `guidance`.

## Layered

`description` is a caption of the input, or `auto`. It steers the split and is not an edit
instruction. Which element lands on which layer cannot be set, and each extra layer adds cost. Check
each layer's transparency before compositing.

## Marks in place of a mask

Draw a red circle or box on the source, then write: "Change the seat inside the red circle to bright
blue leather. Remove the red circle. Keep everything else unchanged." Size the mark to the full
change and keep it off important features: the model invents what the line covers. A mark guides the
edit and protects nothing.

## Extending the canvas

Pad the image with black bands before upload, ask to fill them, and add "Keep the original part of
image 1 unchanged."

## Character sheets and new poses

Build a sheet from a full-body image on a landscape size, "Create a character reference sheet of the
woman in image 1, three full body views side by side, front, side, and back, plain background". On
Qwen Image 3.5, front and back views can be off: check each one.

For a new pose, pass the sheet, not one portrait, and state that the views show one character. A
pose image as image 2 returns a similar pose, not an identical one.
