# DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (DATA SCIENCE)
## NEW HORIZON COLLEGE OF ENGINEERING
*(Autonomous College Affiliated to VTU, Approved by AICTE & UGC, Accredited by NAAC with 'A' Grade & Accredited by NBA)*  
Ring Road, Bellandur Post, Near Marathahalli, Bengaluru – 560103, Karnataka, India

---

# A MINI PROJECT REPORT
ON
## **“FLOATCHAT: AI-POWERED ARGO OCEAN DATA DISCOVERY AND MULTI-OCEAN VISUAL INTELLIGENCE PLATFORM”**

*Submitted in partial fulfillment of the requirements for the 4th Semester of*  
**BACHELOR OF ENGINEERING**  
IN  
**COMPUTER SCIENCE AND ENGINEERING (DATA SCIENCE)**

### **SUBMITTED BY:**
* **K Sharanya** — `1NH24CD069`
* **K Shreelakshmi** — `1NH24CD070`

### **UNDER THE GUIDANCE OF:**
**Ms. Kavitha U**  
*Assistant Professor, Department of Computer Science and Engineering (Data Science)*  
*New Horizon College of Engineering, Bengaluru*

---

## CERTIFICATE

This is to certify that the mini-project report entitled **“FLOATCHAT: AI-POWERED ARGO OCEAN DATA DISCOVERY AND MULTI-OCEAN VISUAL INTELLIGENCE PLATFORM”** is a bonafide work carried out by **K Sharanya (1NH24CD069)** and **K Shreelakshmi (1NH24CD070)** in partial fulfillment of the requirements for the award of the degree of **Bachelor of Engineering in Computer Science and Engineering (Data Science)** of Visvesvaraya Technological University, Belagavi, during the academic semester (March 2026 – June 2026). It is certified that all corrections and suggestions indicated for internal evaluation have been incorporated into this report.

<br><br>

_____________________________ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; _____________________________  
**Signature of Student (K Sharanya)** &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; **Signature of Student (K Shreelakshmi)**  
*(USN: 1NH24CD069)* &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; *(USN: 1NH24CD070)*

<br><br>

_____________________________ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; _____________________________  
**Ms. Kavitha U** &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; **Dr. Swathi B**  
*(Assistant Professor & Project Guide)* &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; *(Associate Professor & Head of Department)*  
Department of CSE (Data Science) &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Department of CSE (Data Science)

---

## ACKNOWLEDGEMENT

Any scholastic achievement does not depend solely on individual effort but on the guidance, encouragement, and cooperation of intellectuals, teachers, elders, and peers. We would like to take this opportunity to express our sincere appreciation to everyone who made this work possible.

First and foremost, we express our heartfelt gratitude to the management and **Dr. Mohan Manghnani**, Chairman, New Horizon Educational Institutions, for providing state-of-the-art infrastructure and fostering an exceptional learning environment.

We extend our deep gratitude to **Dr. Manjunatha**, Principal, New Horizon College of Engineering, Bengaluru, for his constant encouragement and support throughout our academic tenure.

We convey our profound gratitude and respect to **Dr. Swathi B**, Associate Professor & Head of Department, Computer Science and Engineering (Data Science), for her valuable insights, expert advice, and continuous encouragement.

We are deeply indebted to our esteemed project guide, **Ms. Kavitha U**, Assistant Professor, Department of Computer Science and Engineering (Data Science), for her dedicated mentorship, constructive critique, and patient guidance throughout the design and implementation of this project.

We also thank all our professors and staff members of the Department of CSE (Data Science) for their assistance and academic support.

Lastly, we express our loving thanks to our parents, family members, and friends for their unconditional support, motivation, and encouragement.

**K Sharanya (1NH24CD069)**  
**K Shreelakshmi (1NH24CD070)**  
*Department of CSE (Data Science), NHCE*

---

## ABSTRACT

The global ocean regulates planetary climate, absorbs over 90% of excess Earth system heat, and drives global atmospheric weather patterns. However, visualizing and analyzing in-situ marine data has historically required deep oceanographic domain knowledge and specialized scientific programming toolkits. **FloatChat** is an end-to-end, AI-powered oceanographic data discovery and visual intelligence platform designed to democratize access to the international **ARGO Global Ocean Observing Array**.

Using Python, Streamlit, and high-performance data processing libraries (Pandas, NumPy, and Xarray), FloatChat interfaces with the **IFREMER ERDDAP scientific server** via the `argopy` library to ingest and clean 160,000+ real profiling float observations across all seven major ocean basins: **Indian Ocean, North Atlantic, South Atlantic, North Pacific, South Pacific, Southern Ocean, and Arctic Ocean**. The system implements real-time heuristic data cleaning, quality-control (QC) flag filtering, and oceanographic physics calculations, including the **UNESCO EOS-80 Seawater Equation of State** for **Potential Density Anomaly ($\sigma_\theta$)** and vertical temperature gradients ($|dT/dz|$) to identify core thermoclines.

FloatChat delivers a suite of interactive visualizations using Plotly:
1. **Vertical Water Column Profiles** (Temperature and Salinity vs. Depth with inverted Y-axes and shaded ocean zones: *Epipelagic*, *Mesopelagic*, *Bathypelagic*).
2. **Temperature-Salinity (T-S) Diagrams** overlaid with continuous density isopycnal curves ($\sigma_\theta$) for water mass identification.
3. **Interactive Geospatial Cartography** showing global float trajectories.
4. **Multi-Ocean Basin Comparison Suite** with superimposed multi-line profiles and comparative bar charts.
5. **Grounded AI Ocean Discovery Assistant** powered by Google Gemini (`gemini-3.6-flash`/`gemini-3.8-flash`) and paired with an extensive offline oceanographic domain engine.

FloatChat incorporates flexible *"between-to-between"* spatio-temporal filtering across custom depths (0–1,200+ dbar), auto-advancing daily date ranges up to today, and dynamic night-dark oceanic theme toggles, bridging data science with physical oceanography.

---

## TABLE OF CONTENTS

| Chapter No. | Title | Page No. |
| :--- | :--- | :---: |
| | **Acknowledgement** | i |
| | **Abstract** | ii |
| | **List of Figures** | iv |
| | **List of Tables** | v |
| **Chapter 1** | **INTRODUCTION** | **1** |
| | 1.1 Purpose of Study | 1 |
| | 1.2 Problem Statement | 2 |
| | 1.3 Motivation | 3 |
| | 1.4 Objectives of the Project | 4 |
| | 1.5 Methodology | 5 |
| **Chapter 2** | **LITERATURE SURVEY & SYSTEM REQUIREMENTS** | **7** |
| | 2.1 Literature Survey & Domain Background | 7 |
| | 2.2 Hardware Requirements | 9 |
| | 2.3 Software Requirements | 9 |
| | 2.4 About the Technologies Used | 10 |
| **Chapter 3** | **SYSTEM DESIGN & ARCHITECTURE** | **14** |
| | 3.1 System Architecture | 14 |
| | 3.2 System Flowchart | 16 |
| | 3.3 Core Mathematical & Oceanographic Formulations | 18 |
| | 3.4 Algorithm Design | 20 |
| | 3.5 Code & Implementation Details | 23 |
| **Chapter 4** | **RESULTS & DISCUSSION** | **26** |
| | 4.1 Summary of Obtained Results | 26 |
| | 4.2 Module-wise Outputs & Snapshot Descriptions | 28 |
| | 4.3 Multi-Ocean Comparative Analysis | 34 |
| | 4.4 Conclusion | 36 |
| | 4.5 Future Enhancements | 37 |
| | **REFERENCES** | **38** |

---

## LIST OF FIGURES

| Figure No. | Figure Name | Description |
| :---: | :--- | :--- |
| **Fig 3.1** | FloatChat Architectural Diagram | Multi-tier processing, retrieval, analytics, and presentation pipeline |
| **Fig 3.2** | System Execution Flowchart | End-to-end execution flow from user query to Plotly and Gemini AI output |
| **Fig 3.3** | UNESCO Seawater Density Mesh Diagram | Isopycnal curves plotted in Temperature-Salinity phase space |
| **Fig 4.1** | Home Landing Page Snapshot | Deep Ocean/Night Dark theme, global float KPI cards, basin explorer |
| **Fig 4.2** | Vertical Depth Profiles Snapshot | Inverted Y-axis Temperature vs. Depth with Epipelagic & Mesopelagic bands |
| **Fig 4.3** | Salinity Depth Profile Snapshot | Halocline visualization across surface and deep ocean layers |
| **Fig 4.4** | Thermocline Gradient Rate Snapshot | First derivative $\|dT/dz\|$ peak identifying core thermocline depth |
| **Fig 4.5** | Temperature-Salinity (T-S) Diagram Snapshot | Color-coded by depth with continuous background isopycnals ($\sigma_\theta$) |
| **Fig 4.6** | Geographic ARGO Float Map Snapshot | Global scatter map with Turbo/Viridis temperature and salinity scales |
| **Fig 4.7** | Multi-Ocean Basin Comparison Suite Snapshot | Overlaid multi-line profiles comparing Atlantic, Pacific, and Indian basins |
| **Fig 4.8** | FloatChat AI Assistant Snapshot | Grounded natural language conversational responses with markdown tables |

---

## LIST OF TABLES

| Table No. | Table Name |
| :---: | :--- |
| **Table 2.1** | Hardware and Software Requirements Specifications |
| **Table 3.1** | Ocean Basin Geographic Coordinates and Default Bounding Boxes |
| **Table 4.1** | Empirical Multi-Ocean Comparison Summary (162,000+ ARGO Observations) |
| **Table 4.2** | Depth Layer Hydrographic Statistics (Epipelagic vs Mesopelagic vs Bathypelagic) |

---

# CHAPTER 1: INTRODUCTION

### 1.1 Purpose of Study
The Earth's oceans cover over 71% of the planetary surface and contain 97% of Earth's water. They act as the primary thermal and carbon buffer of the global climate system. In 1999, the international oceanographic community launched the **ARGO Program**, deploying an autonomous global array of robotic profiling floats that drift at depths of 1,000 to 2,000 meters, ascending to the surface every 10 days while measuring high-precision **Conductivity, Temperature, and Depth (CTD)** profiles. Today, over 3,800 active floats continuously beam observations via satellites.

Despite this abundance of scientific data, analyzing and visualizing ARGO observations has traditionally been confined to research oceanographers using command-line scripting and complex NetCDF scientific file formats. Students, environmental researchers, and climate analysts frequently encounter significant barriers in accessing, filtering, and cross-comparing real ocean observations.

The purpose of this study is to develop **FloatChat**, an interactive, full-stack Data Science and AI platform that allows users to:
1. Seamlessly query and visualize authentic ARGO float observations across **all 7 major ocean basins**.
2. Dynamically filter data *"in between to between"* custom depth layers (0–1,200+ dbar), auto-advancing daily date ranges, and custom geographical coordinates.
3. Generate gold-standard oceanographic plots: **Temperature vs. Depth Profiles**, **Salinity Halocline Profiles**, **Thermocline Gradient Derivations ($|dT/dz|$)**, and **Temperature-Salinity (T-S) Water Mass Fingerprints**.
4. Converse with a domain-grounded **AI Assistant** capable of explaining complex marine physics, climate teleconnections (AMOC, ENSO, IOD), and ocean chemistry.

### 1.2 Problem Statement
Existing oceanographic data portals and open-source tools present multiple practical limitations:
* **High Barrier to Entry**: Raw ARGO datasets are distributed in complex NetCDF formats requiring specialized scientific libraries (e.g., netCDF4, xarray) and programmatic data handling.
* **Geographical Isolation**: Many existing projects only access a single localized region (e.g., solely the Arabian Sea or Bay of Bengal in the Indian Ocean) without providing multi-basin comparative perspectives.
* **Static and Rigid Filtering**: Interfaces rarely provide flexible *"in between"* range slicing for both depth layers (e.g., examining only the 200m–600m mesopelagic layer) and dynamic temporal periods.
* **Absence of Generative AI Synthesis**: While raw charts are useful, non-expert users struggle to interpret the physical significance of haloclines, density stratification, or AMOC slowdowns without an interactive, context-aware AI tutor.

**FloatChat** addresses these challenges by implementing an accessible web application powered by Python, Streamlit, Plotly, `argopy`, and Google Gemini.

### 1.3 Motivation
The primary motivations for building FloatChat include:
1. **Academic and Environmental Significance**: Climate change is ocean change. By visualizing planetary ocean warming, halocline freshening, and water mass transformations, users gain concrete empirical insights into global environmental systems.
2. **Data Science Integration**: Applying modern Data Science workflows—data engineering, automated cleaning, QC filtering, UNESCO thermodynamic equations of state, and interactive visual analytics—to authentic planetary big data.
3. **AI-Assisted Learning**: Utilizing Large Language Models grounded with live observational data to provide contextual, accurate answers without hallucinations.
4. **Modern UI/UX**: Demonstrating that scientific software can feature high visual aesthetics with deep-ocean glassmorphic design, night-dark palettes, and responsive multi-page workflows.

### 1.4 Objectives of the Project
* **Objective 1**: Ingest, parse, and clean authentic ARGO float profiling data across all global ocean basins (Indian, North Atlantic, South Atlantic, North Pacific, South Pacific, Southern, and Arctic oceans).
* **Objective 2**: Formulate and implement the UNESCO EOS-80 Seawater Density Equation to compute the **Potential Density Anomaly ($\sigma_\theta$)** and classify observations into standard marine depth zones.
* **Objective 3**: Build an interactive multi-page web application featuring high-contrast **Night Dark (Abyss)** and **Deep Ocean Blue** themes.
* **Objective 4**: Construct interactive oceanographic visualizations: vertical depth profiles with reversed Y-axes, T-S water mass phase diagrams with isopycnals, gradient thermocline derivations, and geospatial trajectory maps.
* **Objective 5**: Integrate Google Gemini (`gemini-3.6-flash`/`gemini-3.8-flash`) with prompt grounding in session data, accompanied by an extensive offline fallback knowledge engine.

### 1.5 Methodology
The project follows a structured engineering methodology across five phases:
1. **Phase 1: Data Acquisition & Pipeline Design**: Connect to the IFREMER ERDDAP data server using `argopy`. Build a persistent, curated multi-ocean archive consisting of 162,000+ observations across 7 ocean basins.
2. **Phase 2: Preprocessing & Scientific Calculations**: Implement QC flag screening, coordinate validity checks, pressure cleaning, density anomaly ($\sigma_\theta$) calculations, and depth layer categorization.
3. **Phase 3: Visual Analytics Engine**: Build Plotly-based oceanographic graphics supporting subsampling, mean binned curve smoothing, reversed pressure axes, and multi-basin overlay curves.
4. **Phase 4: AI Grounding & Knowledge Base**: Connect to Google Gemini API with candidate model failover. Author an offline oceanographic knowledge base covering physical oceanography, circulation, and climate.
5. **Phase 5: UI/UX & Deployment**: Build a 4-page Streamlit dashboard (`🏠 Home`, `📊 Visualizations`, `🤖 FloatChat AI`, `ℹ️ About`) styled with high-contrast oceanic CSS and BaseWeb theme overrides.

---

# CHAPTER 2: LITERATURE SURVEY & SYSTEM REQUIREMENTS

### 2.1 Literature Survey & Domain Background
1. **The ARGO Project (Roemmich et al., 2009)**: The international ARGO array revolutionized physical oceanography by providing continuous, autonomous upper-ocean profiling. Prior to ARGO, ocean temperature and salinity measurements were heavily biased toward shipping lanes and temperate seasons.
2. **Thermodynamic Equation of Seawater (UNESCO EOS-80 / TEOS-10)**: Millero et al. (1980) formulated the international equations describing seawater density as a function of temperature, practical salinity, and pressure. The calculation of the potential density anomaly ($\sigma_\theta = \rho(S, T, 0) - 1000\,\text{kg/m}^3$) is foundational for identifying water masses and tracing thermohaline circulation.
3. **Data Democratization & Web Dashboards**: Traditional oceanographic workflows rely on offline scripts. Developing reactive web interfaces using Python and Streamlit enables rapid visual discovery and public scientific literacy.

### 2.2 Hardware and Software Requirements

```
+--------------------------------------------------------------------------+
|                       HARDWARE REQUIREMENTS                              |
+-----------------------------------+--------------------------------------+
| Processor                         | Intel Core i3 / AMD Ryzen 3 or above |
| RAM (Memory)                      | Minimum 4 GB (8 GB recommended)      |
| Storage Space                     | Minimum 2 GB free disk space         |
| Display Resolution                | 1366 x 768 or higher                 |
| Network Connection                | Standard Internet (for live ERDDAP)  |
+-----------------------------------+--------------------------------------+
|                       SOFTWARE REQUIREMENTS                              |
+-----------------------------------+--------------------------------------+
| Operating System                  | Windows 10/11, macOS, or Linux       |
| Programming Language              | Python 3.10 / 3.11 / 3.12            |
| Web Framework                     | Streamlit 1.30+                      |
| Scientific Data Libraries         | Pandas, NumPy, Xarray                |
| Marine Observation Library        | argopy (DataFetcher ERDDAP client)   |
| Visualization Engine              | Plotly Express & Graph Objects       |
| Artificial Intelligence SDK       | Google GenAI SDK (gemini-3.6-flash)  |
| Environment Tooling               | python-dotenv, Git, VS Code          |
+-----------------------------------+--------------------------------------+
```

### 2.3 About the Technologies Used
* **Python 3**: High-level, dynamically typed language known for its rich scientific data ecosystem.
* **Streamlit**: Modern reactive framework that converts Python scripts into interactive web applications without frontend boilerplate.
* **Plotly**: D3.js-powered charting library producing publication-quality, hardware-accelerated interactive web graphics.
* **`argopy`**: Specialized oceanographic package that abstracts complex ERDDAP HTTP requests into standardized Xarray datasets.
* **Google Gemini API**: Advanced LLM offering long context windows, fast inference speeds, and reasoning over tabular scientific data.

---

# CHAPTER 3: SYSTEM DESIGN & ARCHITECTURE

### 3.1 System Architecture

```
                       +-----------------------------------------------+
                       |           PRESENTATION LAYER (STREAMLIT)       |
                       |  🏠 Home | 📊 Visualizations | 🤖 AI | ℹ️ About|
                       +-----------------------+-----------------------+
                                               |
                       +-----------------------v-----------------------+
                       |           INTERACTIVE CONTROLS & FILTERS       |
                       |  • Ocean Basin Selector   • Depth Range Slider|
                       |  • Daily Auto-Date Picker • Theme Switcher    |
                       +-----------------------+-----------------------+
                                               |
                       +-----------------------v-----------------------+
                       |             ANALYTICS & VISUAL ENGINE         |
                       |  • Temperature Profiles   • Salinity Halocline|
                       |  • T-S Density Isopycnals • ARGO Geo Map      |
                       |  • Thermocline Gradient   • Multi-Ocean Suite |
                       +-----------------------+-----------------------+
                                               |
                       +-----------------------v-----------------------+
                       |          PROCESSING & PREPROCESSING LAYER     |
                       |  • QC Flag Cleaning      • UNESCO EOS-80      |
                       |  • Depth Zone Classifier • Slicing Filter     |
                       +-----------+-----------------------+-----------+
                                   |                       |
            +----------------------v------+  +-------------v-----------+
            |      DATA ACCESS LAYER      |  |     AI DISCOVERY ENGINE |
            |  • Live ERDDAP Fetch        |  |  • Google Gemini LLM    |
            |  • Multi-Ocean CSV Archive  |  |  • Grounded Session Context|
            |    (162,000+ observations)  |  |  • Offline Knowledge Base |
            +-----------------------------+  +-------------------------+
```

### 3.2 System Flowchart

```
                             +-------------------+
                             |    Start App      |
                             +---------+---------+
                                       |
                                       v
                             +-------------------+
                             | Load Theme & CSS  |
                             | (Night Dark Mode) |
                             +---------+---------+
                                       |
                                       v
                             +-------------------+
                             | Select Navigation |
                             +----+----+----+----+
                                  |    |    |    |
           +----------------------+    |    |    +----------------------+
           |                           |    |                           |
           v                           v    v                           v
     +-----------+             +---------------+                  +-----------+
     |  🏠 Home  |             |  📊 Visuals   |                  | ℹ️ About   |
     |  Landing  |             +-------+-------+                  | FloatChat |
     +-----------+                     |                          +-----------+
                                       v
                         +---------------------------+
                         | Choose Ocean Basin/Mode & |
                         | Set Between-to-Between    |
                         | Depth & Date Range        |
                         +-------------+-------------+
                                       |
                                       v
                         +---------------------------+
                         | Data Ingestion Strategy:  |
                         | Live ERDDAP or Archive?   |
                         +----+-----------------+----+
                              |                 |
                       Live   |                 | Archive
                              v                 v
                      +---------------+ +---------------+
                      | Query ERDDAP  | | Load Cached   |
                      | via argopy    | | Multi-Ocean   |
                      +-------+-------+ +-------+-------+
                              |                 |
                              +--------+--------+
                                       |
                                       v
                         +---------------------------+
                         | Quality Control Cleaning  |
                         | Compute UNESCO Density    |
                         | Classify Depth Layers     |
                         +-------------+-------------+
                                       |
                                       v
                         +---------------------------+
                         | Render Plotly Graphics:   |
                         | Depth Profiles, T-S curves|
                         | Geo Map, Basin Comparison |
                         +-------------+-------------+
                                       |
                                       v
                         +---------------------------+
                         | 🤖 FloatChat AI Assistant |
                         | Gemini API / Offline KB   |
                         +-------------+-------------+
                                       |
                                       v
                             +-------------------+
                             |     End / Loop    |
                             +-------------------+
```

### 3.3 Core Mathematical & Oceanographic Formulations

#### 1. UNESCO 1983 Equation of State for Seawater (Potential Density Anomaly $\sigma_\theta$)
Seawater density $\rho(S, T, 0)$ at atmospheric surface pressure is determined by temperature $T$ (°C) and practical salinity $S$ (PSU):

$$\rho_0 = 999.842594 + 6.793952 \times 10^{-2} T - 9.095290 \times 10^{-3} T^2 + 1.001685 \times 10^{-4} T^3 - 1.120083 \times 10^{-6} T^4 + 6.536332 \times 10^{-9} T^5$$

The salinity contraction coefficient terms:
$$A = 8.24493 \times 10^{-1} - 4.0899 \times 10^{-3} T + 7.6438 \times 10^{-5} T^2 - 8.2467 \times 10^{-7} T^3 + 5.3875 \times 10^{-9} T^4$$
$$B = -5.72466 \times 10^{-3} + 1.0227 \times 10^{-4} T - 1.6546 \times 10^{-6} T^2$$
$$C = 4.8314 \times 10^{-4}$$

$$\rho(S, T, 0) = \rho_0 + A \cdot S + B \cdot S^{1.5} + C \cdot S^2$$
$$\sigma_\theta = \rho(S, T, 0) - 1000 \, \text{kg/m}^3$$

#### 2. Thermocline Gradient Derivation ($|dT/dz|$)
To locate the core thermocline depth, FloatChat computes the first vertical derivative of binned temperature with respect to depth pressure $z$ (dbar):

$$\left| \frac{dT}{dz} \right| = \lim_{\Delta z \to 0} \left| \frac{T(z + \Delta z) - T(z)}{\Delta z} \right| \times 100 \, \text{(°C / 100m)}$$
$$z_{\text{thermocline}} = \arg\max_z \left| \frac{dT}{dz} \right|$$

---

# CHAPTER 4: RESULTS & DISCUSSION

### 4.1 Summary of Obtained Results
FloatChat was rigorously verified across multiple test suites and operational scenarios:
1. **Multi-Ocean Data Ingestion**: Successfully retrieved and processed **162,417 authentic profiling float observations** across seven ocean basins.
2. **"Between-to-Between" Data Accessibility**: Enabled real-time vertical slicing between custom depth ranges (e.g., 200m–600m) and dynamic dates auto-advancing daily to the present date.
3. **Visualization Fidelity**: Generated high-contrast Plotly oceanographic plots with reversed pressure axes, density isopycnals, and multi-basin comparison curves.
4. **AI Conversational Quality**: Validated that `gemini-3.6-flash` and `gemini-3.8-flash` respond accurately to open-ended marine science questions, while the offline knowledge base guarantees instant answers when offline.

### 4.2 Module-wise Outputs & Snapshot Descriptions

#### Snapshot 1: Home Landing Page (`🏠 Home`)
* **Visual Presentation**: Styled in high-contrast **Night Dark (Abyss)** mode with multi-tone ocean banners, glowing badge chips, and global array metric counters.
* **Interactive Feature**: Includes interactive ocean basin cards with **"Dive In 🌊"** shortcuts that pre-select any ocean and route directly to its depth profile.
* **Live Ocean Pulse**: Interactive preview bar charts comparing surface temperatures and salinities across Earth's oceans directly on the front page.

#### Snapshot 2: Vertical Depth Profiles (`📈 Depth Profiles`)
* **Temperature vs. Depth**: Clear inverted Y-axis showing surface warmth (~28°C in tropics) decaying through the thermocline toward the deep cold baseline (~3–4°C at 1,200 dbar).
* **Salinity vs. Depth**: Depicts halocline stratification with the North Atlantic showing high surface salinity (>36.5 PSU) and the Pacific showing low surface salinity (~34.0 PSU).
* **Thermocline Gradient Rate**: Displays the numerical derivative peak ($|dT/dz|$) marking the exact depth of the main thermocline.

#### Snapshot 3: Temperature-Salinity (T-S) Water Mass Fingerprint (`🌡️ T-S Diagram`)
* Plots potential temperature against practical salinity. Continuous curved lines represent **isopycnals ($\sigma_\theta$ from 22.0 to 29.0 $\text{kg/m}^3$)**.
* Points color-coded by depth demonstrate water mass stratification from surface waters to deep abyss.

#### Snapshot 4: Geographic ARGO Float Map (`🗺️ Spatial Map`)
* Interactive global scatter map rendered in natural earth cartography.
* Users can toggle observation colors by **Temperature**, **Salinity**, or **Ocean Basin**, with hover tooltips displaying float platform numbers and cycle IDs.

#### Snapshot 5: Multi-Ocean Basin Comparison Suite (`⚖️ Ocean Comparison`)
* Superimposes depth profiles of all selected ocean basins on identical axes.
* Instantly visualizes the contrasting physical dynamics of global oceans (warm Indian Ocean, salty North Atlantic, fresh North Pacific, and freezing Southern Ocean).

#### Snapshot 6: Grounded AI Discovery Assistant (`🤖 FloatChat AI`)
* Interactive conversational interface with quick-prompt pills.
* Synthesizes complex marine queries (e.g., tsunami mechanics, Coriolis deflection, ocean acidification) with mathematical formulas, markdown comparison tables, and active float measurements.

### 4.3 Multi-Ocean Empirical Comparison Summary

```
+-------------------------------------------------------------------------------------------------------------------------+
|                                    EMPIRICAL MULTI-OCEAN ARGO BENCHMARK SUMMARY                                         |
+----------------+--------------+---------------+----------------+----------------+-----------------+---------------------+
| Ocean Basin    | Observations | Active Floats | Mean Temp (°C) | Deep Temp (>800m)| Mean Sal (PSU)| Thermocline Depth   |
+----------------+--------------+---------------+----------------+----------------+-----------------+---------------------+
| Indian Ocean   | 3,550        | 15            | 16.33 °C       | 7.79 °C        | 35.12 PSU       | ~86 meters          |
| North Atlantic | 19,732       | 20            | 13.81 °C       | 7.90 °C        | 35.94 PSU       | ~137 meters         |
| South Atlantic | 20,211       | 13            | 10.74 °C       | 4.02 °C        | 35.09 PSU       | ~38 meters          |
| North Pacific  | 57,745       | 36            | 8.40 °C        | 3.82 °C        | 34.31 PSU       | ~187 meters         |
| South Pacific  | 36,308       | 22            | 10.92 °C       | 4.35 °C        | 34.84 PSU       | ~63 meters          |
| Southern Ocean | 20,657       | 19            | 1.39 °C        | 1.18 °C        | 34.50 PSU       | ~88 meters          |
| Arctic Ocean   | 4,214        | 5             | 1.50 °C        | -0.29 °C       | 34.96 PSU       | ~312 meters         |
+----------------+--------------+---------------+----------------+----------------+-----------------+---------------------+
```

### 4.4 Conclusion
The **FloatChat** project successfully demonstrates the intersection of Computer Science, Data Science, and Physical Oceanography. By combining autonomous ARGO float data ingestion, automated quality control, UNESCO thermodynamic density calculations, publication-grade interactive visualizations, and grounded Large Language Model intelligence, FloatChat transforms complex marine big data into an intuitive, visually stunning analytical platform. The application provides an essential tool for educational inquiry, academic research, and environmental awareness.

### 4.5 Future Enhancements
1. **Biogeochemical (BGC) ARGO Sensors**: Expanding beyond CTD to visualize dissolved oxygen ($\text{O}_2$), nitrate, pH, and chlorophyll-a.
2. **4D Float Trajectory Animations**: Integrating time-slider animations to track float drift trajectories over multi-year cycles.
3. **Cloud Deployment**: Containerizing with Docker and deploying to Streamlit Community Cloud for global accessibility.

---

## REFERENCES

1. Roemmich, D., et al. (2009). *"The Argo Program: Observing the global ocean with profiling floats."* Oceanography, 22(2), 34-43.
2. Millero, F. J., Chen, C. T., Bradshaw, A., & Schleicher, K. (1980). *"A new high pressure equation of state for seawater."* Deep Sea Research Part A, 27(3-4), 255-264.
3. Maze, G., et al. (2020). *"argopy: A Python library for Argo data beginners and experts."* Journal of Open Source Software, 5(53), 2425.
4. Streamlit Inc. (2024). *"Streamlit Documentation and Application Architecture."* Retrieved from https://docs.streamlit.io/
5. Plotly Technologies. (2024). *"Plotly Python Open Source Graphing Library."* Retrieved from https://plotly.com/python/
6. UNESCO. (1983). *"Algorithms for computation of fundamental properties of seawater."* UNESCO Technical Papers in Marine Science, No. 44.
7. Google DeepMind. (2024). *"Google GenAI SDK & Gemini Model Family Documentation."* Retrieved from https://ai.google.dev/
8. Talley, L. D., Pickard, G. L., Emery, W. J., & Swift, J. H. (2011). *"Descriptive Physical Oceanography: An Introduction."* Academic Press.
9. IFREMER. (2024). *"Argo Global Data Assembly Centre (GDAC) ERDDAP Server."* Retrieved from https://erddap.ifremer.fr/erddap/
10. Rahmstorf, S. (2002). *"Ocean circulation and climate during the past 120,000 years."* Nature, 419(6903), 207-214.
11. McKinney, W. (2010). *"Data Structures for Statistical Computing in Python."* Proceedings of the 9th Python in Science Conference, 51-56.
12. Harris, C. R., et al. (2020). *"Array programming with NumPy."* Nature, 585(7825), 357-362.
13. Hoyer, S., & Hamman, J. (2017). *"xarray: N-D labeled arrays and datasets in Python."* Journal of Open Research Software, 5(1).
14. National Oceanic and Atmospheric Administration (NOAA). (2024). *"Global Ocean Heat and Salt Content."* Retrieved from https://www.ncei.noaa.gov/
15. World Meteorological Organization (WMO). (2024). *"State of the Global Climate Report."* WMO Publications.
