from __future__ import annotations

import numpy as np
from PIL import Image
import unittest

from lambda_function import prepare_image


class PreprocessingTest(unittest.TestCase):
    def test_shape_dtype_and_normalization(self) -> None:
        image = Image.new("RGB", (8, 6), color=(255, 0, 0))
        tensor = prepare_image(image)

        self.assertEqual(tensor.shape, (1, 3, 200, 200))
        self.assertEqual(tensor.dtype, np.float32)
        np.testing.assert_allclose(tensor[0, 0, 0, 0], (1.0 - 0.485) / 0.229)
        np.testing.assert_allclose(tensor[0, 1, 0, 0], (0.0 - 0.456) / 0.224)
        np.testing.assert_allclose(tensor[0, 2, 0, 0], (0.0 - 0.406) / 0.225)


if __name__ == "__main__":
    unittest.main()
