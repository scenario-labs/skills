"""MediaPipe Tasks for the clip tools: pose, selfie matte and face landmarks, on the models scaffold.sh fetched into models/.
usage: from mp_tasks import image, pose_landmarker   (also selfie_segmenter, face_landmarker)"""
import os, sys, cv2, mediapipe as mp

V = mp.tasks.vision


def model(name):
    path = f'models/{name}'
    # The mediapipe wheel ships no model, and scaffold.sh is where each one is checked against its SHA-256.
    if not os.path.isfile(path): sys.exit(f'{path} is missing: run the tool from the project folder, or run scaffold.sh again there to fetch and check the MediaPipe models.')
    return mp.tasks.BaseOptions(model_asset_path=path)


def task(kind, options):
    try: return kind.create_from_options(options)
    # MediaPipe's Linux wheel links the system libEGL and libGLESv2, which a server or container image often lacks.
    except OSError as e: sys.exit(f'MediaPipe could not load: {e}. On Linux it needs the system libEGL and libGLESv2 (Debian or Ubuntu: apt-get install libegl1 libgles2).')


def image(bgr):
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))


def pose_landmarker(**kw):
    """Video mode: detect_for_video(image(frame), ms) with rising timestamps -> .pose_landmarks, one list of 33 per body."""
    return task(V.PoseLandmarker, V.PoseLandmarkerOptions(base_options=model('pose_landmarker_full.task'), running_mode=V.RunningMode.VIDEO, **kw))


def selfie_segmenter():
    """Image mode: segment(image(frame)).confidence_masks[0].numpy_view() is float32 (h, w, 1), 1 = person."""
    return task(V.ImageSegmenter, V.ImageSegmenterOptions(base_options=model('selfie_segmenter.tflite'), output_confidence_masks=True, output_category_mask=False))


def face_landmarker():
    """Video mode: detect_for_video(image(frame), ms) with rising timestamps -> .face_landmarks, one list of 478 per face."""
    return task(V.FaceLandmarker, V.FaceLandmarkerOptions(base_options=model('face_landmarker.task'), running_mode=V.RunningMode.VIDEO, num_faces=1))
