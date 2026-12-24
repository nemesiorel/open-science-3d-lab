# Third-Party Software & Asset Licenses

This repository (`open-science-3d-lab`) is released under the [MIT License](./LICENSE) for all original source code, pipelines, HTML/JS interfaces, and tests authored by Patrick Kamdem Fotso.

Third-party libraries and planetary textures vendored in this repository retain their respective licenses and attributions below.

---

## 1. Three.js (`vendor/three.module.js`)

- **Component:** Three.js `r169` (`vendor/three.module.js`)
- **Upstream:** https://github.com/mrdoob/three.js
- **License:** MIT License (`SPDX-License-Identifier: MIT`)
- **Copyright:** Copyright © 2010–2024 three.js authors

```text
The MIT License

Copyright © 2010-2024 three.js authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

---

## 2. Planetary Textures (`terre/assets/`)

- **Files:**
  - `terre/assets/earth_atmos_2048.jpg`
  - `terre/assets/earth_normal_2048.jpg`
  - `terre/assets/earth_specular_2048.jpg`
  - `terre/assets/earth_clouds_1024.png`
- **Upstream:** Three.js examples planetary textures (`examples/textures/planets/`), derived from NASA Visible Earth / Blue Marble imagery.
- **License:** MIT License (Three.js examples distribution) / Public Domain (NASA Visible Earth imagery — NASA Media Usage Guidelines).

---

## 3. External Scientific Datasets

Primary scientific datasets consumed by the Python pipelines (`pipelines/`) are documented with their exact URLs, citations, and usage terms in [SOURCES.md](./SOURCES.md).
