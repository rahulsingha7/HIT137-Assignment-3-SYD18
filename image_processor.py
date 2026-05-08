import cv2
import random
import numpy as np


class Difference:
    """
    Stores information about one difference region.
    """

    def __init__(self, x, y, width, height, alteration_type):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.alteration_type = alteration_type
        self.found = False

    def get_center(self):
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        return center_x, center_y

    def contains_point(self, click_x, click_y, tolerance=10):
        return (
            self.x - tolerance <= click_x <= self.x + self.width + tolerance
            and self.y - tolerance <= click_y <= self.y + self.height + tolerance
        )

    def overlaps_with(self, other, padding=20):
        return not (
            self.x + self.width + padding < other.x
            or other.x + other.width + padding < self.x
            or self.y + self.height + padding < other.y
            or other.y + other.height + padding < self.y
        )


class ImageProcessor:
    """
    Handles image resizing and OpenCV-based image modifications.
    """

    def __init__(self):
        self.differences = []

    def resize_image(self, image, max_width=500, max_height=400):
        height, width = image.shape[:2]

        scale_width = max_width / width
        scale_height = max_height / height
        scale = min(scale_width, scale_height)

        new_width = int(width * scale)
        new_height = int(height * scale)

        resized_image = cv2.resize(image, (new_width, new_height))
        return resized_image

    def create_modified_image(self, original_image):
        self.differences = []

        modified_image = original_image.copy()
        image_height, image_width = modified_image.shape[:2]

        max_attempts = 300
        attempts = 0

        while len(self.differences) < 5 and attempts < max_attempts:
            attempts += 1

            region_width = random.randint(35, 70)
            region_height = random.randint(35, 70)

            if image_width <= region_width + 20 or image_height <= region_height + 20:
                continue

            x = random.randint(10, image_width - region_width - 10)
            y = random.randint(10, image_height - region_height - 10)

            alteration_type = random.choice(
                [
                    "colour_shift",
                    "brightness_change",
                    "blur_patch"
                ]
            )

            new_difference = Difference(
                x=x,
                y=y,
                width=region_width,
                height=region_height,
                alteration_type=alteration_type
            )

            if self.is_non_overlapping(new_difference):
                self.apply_alteration(modified_image, new_difference)
                self.differences.append(new_difference)

        return modified_image, self.differences

    def is_non_overlapping(self, new_difference):
        for existing_difference in self.differences:
            if new_difference.overlaps_with(existing_difference):
                return False
        return True

    def apply_alteration(self, image, difference):
        x = difference.x
        y = difference.y
        width = difference.width
        height = difference.height

        region = image[y:y + height, x:x + width]

        if difference.alteration_type == "colour_shift":
            self.apply_colour_shift(region)

        elif difference.alteration_type == "brightness_change":
            self.apply_brightness_change(region)

        elif difference.alteration_type == "blur_patch":
            self.apply_blur_patch(region)

    def apply_colour_shift(self, region):
        shift = np.array([25, -15, 20])
        changed_region = np.clip(region.astype(np.int16) + shift, 0, 255)
        region[:] = changed_region.astype(np.uint8)

    def apply_brightness_change(self, region):
        brightness_value = random.choice([-35, 35])
        changed_region = np.clip(region.astype(np.int16) + brightness_value, 0, 255)
        region[:] = changed_region.astype(np.uint8)

    def apply_blur_patch(self, region):
        blurred_region = cv2.GaussianBlur(region, (15, 15), 0)
        region[:] = blurred_region