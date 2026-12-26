from dataclasses import dataclass

import gi

gi.require_version("Gst", "1.0")
gi.require_version("GstVideo", "1.0")

from gi.repository import Gst, GstVideo


@dataclass(frozen=True)
class VideoFrame:
    width: int
    height: int
    data: bytes


class VideoReceiver:

    def __init__(self, port=5600, test_source=False):
        Gst.init(None)

        self.port = port
        self.test_source = test_source

        self.pipeline = None
        self.sink = None

    def start(self):
        if self.pipeline is not None:
            return

        if self.test_source:
            source = (
                "videotestsrc is-live=true ! "
                "video/x-raw,width=640,height=480,framerate=30/1 ! "
            )
        else:
            source = (
                f"udpsrc port={self.port} "
                'caps="application/x-rtp,media=video,'
                'encoding-name=H264,clock-rate=90000,payload=96" ! '
                "rtph264depay ! "
                "h264parse ! "
                "avdec_h264 ! "
            )

        pipeline_description = (
            source +
            "videoconvert ! "
            "video/x-raw,format=RGB ! "
            "appsink name=sink max-buffers=1 drop=true sync=false"
        )

        self.pipeline = Gst.parse_launch(pipeline_description)
        self.sink = self.pipeline.get_by_name("sink")

        result = self.pipeline.set_state(Gst.State.PLAYING)

        if result == Gst.StateChangeReturn.FAILURE:
            self.stop()
            raise RuntimeError("Video pipeline could not start.")

    def read_frame(self, timeout_ms=200):
        if self.pipeline is None:
            raise RuntimeError("Video receiver is not running.")

        sample = self.sink.emit(
            "try-pull-sample",
            timeout_ms * Gst.MSECOND
        )

        message = self.pipeline.get_bus().pop_filtered(
            Gst.MessageType.ERROR
        )

        if message is not None:
            error, debug = message.parse_error()
            raise RuntimeError(error.message)

        if sample is None:
            return None

        info = GstVideo.VideoInfo.new_from_caps(
            sample.get_caps()
        )

        buffer = sample.get_buffer()
        raw_data = bytes(
            buffer.extract_dup(0, buffer.get_size())
        )

        meta = GstVideo.buffer_get_video_meta(buffer)
        layout = meta if meta is not None else info

        stride = layout.stride[0]
        offset = layout.offset[0]
        row_size = info.width * 3

        data = b"".join(
            raw_data[offset + y * stride:
                     offset + y * stride + row_size]
            for y in range(info.height)
        )

        return VideoFrame(
            width=info.width,
            height=info.height,
            data=data
        )

    def stop(self):
        if self.pipeline is not None:
            self.pipeline.set_state(Gst.State.NULL)

        self.pipeline = None
        self.sink = None
