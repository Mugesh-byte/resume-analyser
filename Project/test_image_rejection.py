import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Ensure we can import resume_parser
sys.path.append(os.getcwd())

from resume_parser import pdf_contains_images
from pdfminer.layout import LTImage, LTFigure

class TestImageDetection(unittest.TestCase):
    @patch('resume_parser.extract_pages')
    def test_image_detection_ltimage(self, mock_extract_pages):
        print("Testing image detection with LTImage...")
        # Mock a page containing an LTImage
        mock_page = MagicMock()
        # Create a mock object that will pass isinstance(obj, LTImage)
        # We can't easily mock isinstance with MagicMock alone usually, 
        # but we can instruct the mock to behave or use the real class if simple.
        # However, LTImage requires args.
        # Better strategy: use side_effect or just create a real LTImage if possible, 
        # or rely on the fact that I'm testing my logic which uses isinstance.
        
        # Actually, python's isinstance checks the class.
        # I'll create a dummy class inheriting from LTImage for testing if needed,
        # or just instantiate LTImage if it's simple.
        # LTImage(bbox)
        
        try:
            img = LTImage([0,0,100,100])
        except:
             # If instantiation fails (e.g. strict args), clean fallback
             img = MagicMock(spec=LTImage)

        mock_page.__iter__.return_value = [img]
        mock_extract_pages.return_value = [mock_page]
        
        result = pdf_contains_images("dummy.pdf")
        self.assertTrue(result, "Should detect LTImage")

    @patch('resume_parser.extract_pages')
    def test_image_detection_ltfigure(self, mock_extract_pages):
        print("Testing image detection inside LTFigure...")
        # Mock a page containing an LTFigure which contains an LTImage
        mock_page = MagicMock()
        
        try:
             img = LTImage([0,0,10,10])
             fig = LTFigure("figure1", [0,0,100,100], None) # name, bbox, matrix
             # LTFigure acts as a container. We need to add the image to it or mock iteration.
             # LTFigure does not seem to have a simple 'add' in all versions, it iterates over its _objs usually?
             # Let's just mock the figure to be iterable.
             
             mock_fig = MagicMock(spec=LTFigure)
             mock_fig.__iter__.return_value = [img]
        except:
             mock_fig = MagicMock(spec=LTFigure)
             mock_fig.__iter__.return_value = [MagicMock(spec=LTImage)]

        mock_page.__iter__.return_value = [mock_fig]
        mock_extract_pages.return_value = [mock_page]
        
        result = pdf_contains_images("dummy.pdf")
        self.assertTrue(result, "Should detect LTImage inside LTFigure")

    @patch('resume_parser.extract_pages')
    def test_no_images(self, mock_extract_pages):
        print("Testing PDF with no images...")
        mock_page = MagicMock()
        mock_page.__iter__.return_value = ["TextLine", "TextBox"] 
        mock_extract_pages.return_value = [mock_page]
        
        result = pdf_contains_images("dummy.pdf")
        self.assertFalse(result, "Should return False for no images")

if __name__ == '__main__':
    unittest.main()
