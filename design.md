# Design System Specification
## Theme: Bugatti Carbon & French Racing Blue (Modern Aerodynamic Minimalism)

### 1. Design Tokens & CLI Setup
* **Theme Configuration**: Initialized via `npx getdesign@latest add bugatti`
* **Taste Skill**: Integrated via `npx skills add Leonxlnx/taste-skill`
* **Components**: Managed via `npx @21st-dev/cli install-skill`

### 2. Color Palette
* **Chassis Black (Background)**: `#0B0C10`
* **Carbon Fiber (Card Surface)**: `#14161D`
* **Bugatti French Blue (Accent / Active)**: `#0047FF` / `#0066FF`
* **Titanium Metallic (Borders / Accents)**: `#2A2D3A`
* **Aero White (Typography Primary)**: `#F4F6FB`
* **Telemetry Cyan (P50/P70 Metrics)**: `#00E5FF`
* **Warning Red (Guardrail Alert)**: `#FF3B30`

### 3. Typography & Layout
* **Header Font**: `Syne` / `Clash Display` (Geometric, bold, mechanical luxury).
* **Body & Mono Font**: `Geist` & `Geist Mono` for telemetry and millisecond timings.
* **Layout**: HUD-style grid with floating carbon panels, subtle glassmorphic backdrop filters (`backdrop-blur-xl`), and brushed titanium borders.

### 4. GSAP Animation Integration
```typescript
import { gsap } from "gsap";
import { CustomEase } from "gsap/CustomEase";
import { CustomBounce } from "gsap/CustomBounce";
import { CustomWiggle } from "gsap/CustomWiggle";
import { RoughEase, ExpoScaleEase, SlowMo } from "gsap/EasePack";
import { Draggable } from "gsap/Draggable";
import { DrawSVGPlugin } from "gsap/DrawSVGPlugin";
import { EaselPlugin } from "gsap/EaselPlugin";
import { Flip } from "gsap/Flip";
import { GSDevTools } from "gsap/GSDevTools";
import { InertiaPlugin } from "gsap/InertiaPlugin";
import { MotionPathHelper } from "gsap/MotionPathHelper";
import { MotionPathPlugin } from "gsap/MotionPathPlugin";
import { MorphSVGPlugin } from "gsap/MorphSVGPlugin";
import { Observer } from "gsap/Observer";
import { Physics2DPlugin } from "gsap/Physics2DPlugin";
import { PhysicsPropsPlugin } from "gsap/PhysicsPropsPlugin";
import { PixiPlugin } from "gsap/PixiPlugin";
import { ScrambleTextPlugin } from "gsap/ScrambleTextPlugin";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { ScrollSmoother } from "gsap/ScrollSmoother";
import { ScrollToPlugin } from "gsap/ScrollToPlugin";
import { SplitText } from "gsap/SplitText";
import { TextPlugin } from "gsap/TextPlugin";

gsap.registerPlugin(
  Draggable, DrawSVGPlugin, EaselPlugin, Flip, GSDevTools, InertiaPlugin,
  MotionPathHelper, MotionPathPlugin, MorphSVGPlugin, Observer, Physics2DPlugin,
  PhysicsPropsPlugin, PixiPlugin, ScrambleTextPlugin, ScrollTrigger, ScrollSmoother,
  ScrollToPlugin, SplitText, TextPlugin, RoughEase, ExpoScaleEase, SlowMo,
  CustomEase, CustomBounce, CustomWiggle
);