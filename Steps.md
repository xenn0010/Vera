┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                           │
│  [Upload Video] [Select Frame] [Click Object] [Enter Sponsors]  │
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│                    CLAUDE ORCHESTRATOR (MCP)                     │
│  - Manages pipeline flow                                         │
│  - Generates FLUX prompts                                        │
│  - Handles error recovery                                        │
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
              ┌────────────┴────────────┐
              ↓                         ↓
┌─────────────────────────┐   ┌─────────────────────────┐
│   VIDEO PREPROCESSING   │   │    SAFETY PIPELINE      │
│  - Extract frames       │   │  - Nemoguard analysis   │
│  - Validate input       │   │  - Brand safety check   │
│  - Frame indexing       │   │  - Scene classification │
└────────┬────────────────┘   └────────┬────────────────┘
         ↓                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      SEGMENTATION PIPELINE                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  SAM 3 Video Object Segmentation (VOS)                   │  │
│  │  Input: Video + click coordinates                        │  │
│  │  Output: Temporal mask sequence (240 frames)             │  │
│  │  Processing: 25-40 seconds on MI300X                     │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────┬────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│                    SCENE ANALYSIS PIPELINE                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Nemotron-nano-vl-8b                                     │  │
│  │  Input: Keyframe + mask region                          │  │
│  │  Output: {                                              │  │
│  │    lighting: {temperature, direction, intensity},       │  │
│  │    perspective: {angle, distance, focal_length},        │  │
│  │    depth_cues: {object_distance, scene_depth},          │  │
│  │    occlusion: {objects_in_front, transparency},         │  │
│  │    color_grading: {dominant_hue, saturation, contrast}  │  │
│  │  }                                                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────┬────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│                   PROMPT ENGINEERING (CLAUDE)                    │
│  Constructs FLUX prompt:                                         │
│  "A {product} photographed in {lighting_direction} lighting,     │
│   color temperature {kelvin}K, {time_of_day} ambient light,     │
│   viewed from {angle} degrees, distance {depth}m,                │
│   matching {movie_aesthetic}, photorealistic, 8k, sharp focus,   │
│   cinematic composition, film grain, {specific_details}"         │
└────────┬────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│                    GENERATION PIPELINE                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  FLUX 1.1 Pro (Fal.ai API)                              │  │
│  │  - Generate reference product image                      │  │
│  │  - Use img2img for consistency across variants          │  │
│  │  - Multiple aspect ratios if needed                     │  │
│  │  Processing: 8-15 seconds per product                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────┬────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│                  BACKGROUND REMOVAL PIPELINE                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  rembg (U2-Net) or SAM                                   │  │
│  │  Input: FLUX-generated product                           │  │
│  │  Output: PNG with alpha channel                          │  │
│  │  Processing: 3-5 seconds                                 │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────┬────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│              GEOMETRIC TRANSFORMATION PIPELINE                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  2D: Perspective transform (homography matrix)           │  │
│  │  3D: Depth-aware projection (MiDaS depth estimation)     │  │
│  │  - Match product orientation to mask geometry            │  │
│  │  - Scale to correct size                                 │  │
│  │  - Align perspective with scene camera                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────┬────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│                    COMPOSITING PIPELINE                          │
│  Per-frame processing (240 frames):                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1. Load original frame                                  │  │
│  │  2. Load SAM mask for this frame                         │  │
│  │  3. Apply Gaussian blur to mask edges (5-10px)           │  │
│  │  4. Transform product to match mask geometry             │  │
│  │  5. Color grading adjustment:                            │  │
│  │     - Match scene color temperature                      │  │
│  │     - Adjust brightness/contrast                         │  │
│  │     - Apply film grain if needed                         │  │
│  │  6. Alpha blending with feathered edges                  │  │
│  │  7. Optional: Add shadow layer                           │  │
│  │  8. Optional: Add motion blur if object moving           │  │
│  │  9. Save composited frame                                │  │
│  └──────────────────────────────────────────────────────────┘  │
│  Processing: 35-60 seconds for 240 frames                        │
└────────┬────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│                   VIDEO ENCODING PIPELINE                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  FFmpeg H.264 encoding                                   │  │
│  │  - Stitch frames to video                                │  │
│  │  - Match original framerate (24fps)                      │  │
│  │  - High bitrate for quality (20-30 Mbps)                 │  │
│  │  - Add original audio track                              │  │
│  │  Processing: 10-15 seconds                               │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────┬────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│                          OUTPUT                                  │
│  [Download Video] [Side-by-side Comparison] [Technical Stats]   │
└─────────────────────────────────────────────────────────────────┘