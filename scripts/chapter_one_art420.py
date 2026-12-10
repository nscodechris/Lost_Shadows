#!/usr/bin/env python3
"""Separate, bounded Chapter I art production; existing v4.0 jobs are untouched."""
from pathlib import Path
import chapter_one_art as pipeline
pipeline.WORK=pipeline.ROOT/'.art_production/chapter-one-v4.2.0'
pipeline.MANIFEST=pipeline.ROOT/'docs/artwork-v4.2.0.json'
if __name__=='__main__':pipeline.main()
