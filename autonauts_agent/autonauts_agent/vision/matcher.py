"""Template matching module for object detection."""
import cv2
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass
from autonauts_agent.config import config


@dataclass
class Detection:
    name: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # x, y, w, h
    center: Tuple[int, int]
    scale: float = 1.0


class TemplateMatcher:
    def __init__(self):
        self.threshold = config.get('vision.template_threshold', 0.85)
        method_name = config.get('vision.template_method', 'TM_CCOEFF_NORMED')
        self.method = getattr(cv2, method_name)
        self.scale_invariant = config.get('vision.scale_invariant', True)
        self.scale_range = config.get('vision.scale_range', [0.8, 1.2])
        self.scale_steps = config.get('vision.scale_steps', 10)
        self.nms_threshold = config.get('vision.nms_threshold', 0.3)
        self.template_dir = Path(config.get('vision.template_dir', 'assets/templates'))
        self.cache_templates = config.get('vision.cache_templates', True)
        self._template_cache: Dict[str, np.ndarray] = {}

    def load_template(self, name: str) -> Optional[np.ndarray]:
        """Load template image from disk."""
        if name in self._template_cache:
            return self._template_cache[name]

        path = self.template_dir / name
        if not path.exists():
            # Try with .png extension
            path = self.template_dir / f"{name}.png"
        if not path.exists():
            return None

        template = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if template is not None and self.cache_templates:
            self._template_cache[name] = template
        return template

    def match(self, frame: np.ndarray, template_name: str,
              threshold: Optional[float] = None,
              region: Optional[Tuple[int, int, int, int]] = None) -> List[Detection]:
        """Match template against frame, optionally in a region."""
        template = self.load_template(template_name)
        if template is None:
            return []

        if region:
            x, y, w, h = region
            search_frame = frame[y:y+h, x:x+w]
            offset_x, offset_y = x, y
        else:
            search_frame = frame
            offset_x, offset_y = 0, 0

        thresh = threshold if threshold is not None else self.threshold

        if self.scale_invariant:
            return self._multi_scale_match(search_frame, template, thresh, offset_x, offset_y, template_name)
        else:
            return self._single_scale_match(search_frame, template, thresh, offset_x, offset_y, template_name)

    def _single_scale_match(self, frame: np.ndarray, template: np.ndarray,
                            threshold: float, offset_x: int, offset_y: int,
                            name: str) -> List[Detection]:
        result = cv2.matchTemplate(frame, template, self.method)
        locations = np.where(result >= threshold)
        detections = []

        for pt in zip(*locations[::-1]):
            x, y = pt
            h, w = template.shape[:2]
            confidence = result[y, x]
            detections.append(Detection(
                name=name,
                confidence=float(confidence),
                bbox=(x + offset_x, y + offset_y, w, h),
                center=(x + offset_x + w // 2, y + offset_y + h // 2)
            ))

        return self._nms(detections)

    def _multi_scale_match(self, frame: np.ndarray, template: np.ndarray,
                           threshold: float, offset_x: int, offset_y: int,
                           name: str) -> List[Detection]:
        detections = []
        h, w = template.shape[:2]
        scales = np.linspace(self.scale_range[0], self.scale_range[1], self.scale_steps)

        for scale in scales:
            new_w, new_h = int(w * scale), int(h * scale)
            if new_w > frame.shape[1] or new_h > frame.shape[0]:
                continue
            scaled_template = cv2.resize(template, (new_w, new_h), interpolation=cv2.INTER_AREA)

            result = cv2.matchTemplate(frame, scaled_template, self.method)
            locations = np.where(result >= threshold)

            for pt in zip(*locations[::-1]):
                x, y = pt
                confidence = result[y, x]
                detections.append(Detection(
                    name=name,
                    confidence=float(confidence),
                    bbox=(x + offset_x, y + offset_y, new_w, new_h),
                    center=(x + offset_x + new_w // 2, y + offset_y + new_h // 2),
                    scale=scale
                ))

        return self._nms(detections)

    def _nms(self, detections: List[Detection]) -> List[Detection]:
        """Non-maximum suppression to remove overlapping detections."""
        if not detections:
            return []

        boxes = np.array([d.bbox for d in detections])
        scores = np.array([d.confidence for d in detections])

        x1 = boxes[:, 0]
        y1 = boxes[:, 1]
        x2 = boxes[:, 0] + boxes[:, 2]
        y2 = boxes[:, 1] + boxes[:, 3]

        areas = (x2 - x1 + 1) * (y2 - y1 + 1)
        order = scores.argsort()[::-1]

        keep = []
        while order.size > 0:
            i = order[0]
            keep.append(i)
            xx1 = np.maximum(x1[i], x1[order[1:]])
            yy1 = np.maximum(y1[i], y1[order[1:]])
            xx2 = np.minimum(x2[i], x2[order[1:]])
            yy2 = np.minimum(y2[i], y2[order[1:]])

            w = np.maximum(0.0, xx2 - xx1 + 1)
            h = np.maximum(0.0, yy2 - yy1 + 1)
            inter = w * h
            ovr = inter / (areas[i] + areas[order[1:]] - inter)

            inds = np.where(ovr <= self.nms_threshold)[0]
            order = order[inds + 1]

        return [detections[i] for i in keep]

    def match_multiple(self, frame: np.ndarray, templates: List[str],
                       threshold: Optional[float] = None) -> Dict[str, List[Detection]]:
        """Match multiple templates against frame."""
        results = {}
        for tmpl in templates:
            results[tmpl] = self.match(frame, tmpl, threshold)
        return results


class UIDetector:
    """Detects UI elements using configured templates."""

    def __init__(self):
        self.matcher = TemplateMatcher()
        self.ui_elements = config.get('game.ui_elements', [])

    def detect_all(self, frame: np.ndarray) -> Dict[str, List[Detection]]:
        """Detect all configured UI elements."""
        results = {}
        for element in self.ui_elements:
            name = element['name']
            template = element['template']
            region_rel = element.get('region')
            threshold = element.get('threshold')

            region_abs = None
            if region_rel and frame is not None:
                h, w = frame.shape[:2]
                region_abs = (
                    int(region_rel[0] * w),
                    int(region_rel[1] * h),
                    int(region_rel[2] * w),
                    int(region_rel[3] * h)
                )

            results[name] = self.matcher.match(frame, template, threshold, region_abs)
        return results

    def is_ui_open(self, frame: np.ndarray, ui_name: str) -> bool:
        """Check if specific UI is open."""
        for element in self.ui_elements:
            if element['name'] == ui_name:
                region_rel = element.get('region')
                threshold = element.get('threshold')
                region_abs = None
                if region_rel and frame is not None:
                    h, w = frame.shape[:2]
                    region_abs = (
                        int(region_rel[0] * w),
                        int(region_rel[1] * h),
                        int(region_rel[2] * w),
                        int(region_rel[3] * h)
                    )
                detections = self.matcher.match(frame, element['template'], threshold, region_abs)
                return len(detections) > 0
        return False