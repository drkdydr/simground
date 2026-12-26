import argparse

from gcs.video.receiver import VideoReceiver


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--udp",
        action="store_true"
    )

    args = parser.parse_args()

    receiver = VideoReceiver(
        test_source=not args.udp
    )

    try:
        receiver.start()

        for i in range(10):
            frame = receiver.read_frame(timeout_ms=3000)

            if frame is None:
                print("No frame received.")
                continue

            print(
                f"Frame {i + 1}: "
                f"{frame.width}x{frame.height}, "
                f"{len(frame.data)} bytes"
            )

    finally:
        receiver.stop()


if __name__ == "__main__":
    main()
