import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=100, bottom=100, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="CCCCCC", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_header(doc, text, level=1):
    h = doc.add_paragraph()
    if level == 1:
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)
        r = h.add_run(text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(14)
        r.font.color.rgb = RGBColor(0, 51, 102) # Navy
    elif level == 2:
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(3)
        r = h.add_run(text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)
        r.font.color.rgb = RGBColor(30, 30, 30)
    elif level == 3:
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(2)
        r = h.add_run(text)
        r.bold = True
        r.italic = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11.5)
        r.font.color.rgb = RGBColor(60, 60, 60)
    return h

def add_para(doc, text="", bold_lead=None, italic_lead=None, space_after=6, indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.first_line_indent = Inches(0.35)
    
    if bold_lead:
        r_bl = p.add_run(bold_lead)
        r_bl.bold = True
        r_bl.font.name = 'Times New Roman'
        r_bl.font.size = Pt(11)
        
    if italic_lead:
        r_il = p.add_run(italic_lead)
        r_il.italic = True
        r_il.font.name = 'Times New Roman'
        r_il.font.size = Pt(11)

    if text:
        r_t = p.add_run(text)
        r_t.font.name = 'Times New Roman'
        r_t.font.size = Pt(11)
    return p

def add_bullet(doc, text, bold_lead=None):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Inches(0.4)
    
    if bold_lead:
        r_bl = p.add_run(bold_lead)
        r_bl.bold = True
        r_bl.font.name = 'Times New Roman'
        r_bl.font.size = Pt(11)
    if text:
        r_t = p.add_run(text)
        r_t.font.name = 'Times New Roman'
        r_t.font.size = Pt(11)
    return p

def add_image_with_caption(doc, image_path, caption_text, width=Inches(6.0)):
    if os.path.exists(image_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(image_path, width=width)

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(12)
        r_cap = p_cap.add_run(caption_text)
        r_cap.italic = True
        r_cap.font.name = 'Times New Roman'
        r_cap.font.size = Pt(10)
        r_cap.font.color.rgb = RGBColor(80, 80, 80)

def add_styled_table(doc, headers, data, col_widths, align_left_cols=None):
    table = doc.add_table(rows=len(data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, color="B0B0B0", sz="4")
    
    # Header row
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].width = col_widths[i]
        set_cell_background(hdr_cells[i], "1F4E79") # Deep Blue
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=120, right=120)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(title)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(255, 255, 255)
    
    # Repeat header across pages
    trPr = table.rows[0]._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

    # Data rows
    for row_idx, row_data in enumerate(data):
        row_cells = table.rows[row_idx + 1].cells
        bg_color = "F9FAFB" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, cell_value in enumerate(row_data):
            row_cells[col_idx].width = col_widths[col_idx]
            set_cell_background(row_cells[col_idx], bg_color)
            set_cell_margins(row_cells[col_idx], top=80, bottom=80, left=100, right=100)
            p = row_cells[col_idx].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            if align_left_cols and col_idx in align_left_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if len(str(cell_value)) > 20 else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(cell_value))
            r.font.name = 'Times New Roman'
            r.font.size = Pt(10)
    
    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_after = Pt(6)

def generate_review_docx(output_filename):
    doc = Document()

    # Standard 1-inch margins
    for sec in doc.sections:
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(1.0)

    # Document Header Title
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(2)
    p_title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_main_title = p_title.add_run("JunkVend: System Flowcharts & Process Architecture Review")
    r_main_title.bold = True
    r_main_title.font.name = 'Times New Roman'
    r_main_title.font.size = Pt(16)
    r_main_title.font.color.rgb = RGBColor(0, 51, 102)

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(16)
    p_sub.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_sub.add_run("Technical Audit, Error Identification, and Architectural Corrections for Capstone Manuscript\nIoT-Based Smart Reverse Vending Machine | MATA Compound, Barangay Culiat, Quezon City")
    r_sub.italic = True
    r_sub.font.name = 'Times New Roman'
    r_sub.font.size = Pt(10.5)
    r_sub.font.color.rgb = RGBColor(80, 80, 80)

    # -------------------------------------------------------------------------
    # 1. EXECUTIVE SUMMARY & VERDICT
    # -------------------------------------------------------------------------
    add_header(doc, "1. Executive Summary & Overall Audit Verdict", level=1)
    add_para(
        doc,
        "This evaluation report examines the four system flowcharts developed for the JunkVend Reverse Vending Machine (RVM). "
        "The project integrates an edge microcomputer (Raspberry Pi 5), a real-time hardware sub-controller (ESP32 NodeMCU), "
        "a camera module running Ultralytics YOLOv8 ONNX object classification, an HX711 anti-fraud load cell, an E18-D80NK infrared "
        "proximity sensor, a JSN-SR04T waterproof ultrasonic bin sensor, and an MG996R servo-driven two-way diverter chute.",
        bold_lead="Project Context: "
    )
    add_para(
        doc,
        "The submitted diagrams accurately capture the functional hardware components and the general operational intent of the kiosk. "
        "However, they contain four critical architectural and procedural errors that violate standard systems engineering principles and "
        "directly contradict the JunkVend hardware/software specification documents. These issues include crediting points before bottle inspection, "
        "calculating incentives before determining accept/reject status, and reversing the master-subordinate control relationship between the "
        "Raspberry Pi 5 and the ESP32. Presenting these diagrams in their current form during a capstone oral defense will invite valid scrutiny from the panel.",
        bold_lead="Overall Audit Verdict: "
    )

    # -------------------------------------------------------------------------
    # 2. DIAGRAM-BY-DIAGRAM DETAILED AUDIT
    # -------------------------------------------------------------------------
    add_header(doc, "2. Comprehensive Diagram-by-Diagram Audit", level=1)

    # Diagram 4 Review
    add_header(doc, "2.1 Diagram 4 Audit: Citizen Intake, Singulation, & Sensor Pipeline", level=2)
    add_para(
        doc,
        "Diagram 4 outlines the initial citizen session and container intake. While the initial sequence of scanning the QCitizen ID and "
        "activating the singulation gear motor is physically accurate, the diagram contains two severe logical breakdowns.",
        bold_lead="Functional Scope: "
    )
    add_bullet(
        doc,
        "An arrow directly connects 'Load bottles (through hopper)' to a red box labeled 'Update balance and history (Linked to QCitizen ID)'. "
        "In any reverse vending system, user accounts must never be credited upon raw bottle loading. The items in the hopper have not yet been singulated, "
        "visually inspected, checked for non-recyclable materials, or weighed for fraud (e.g., liquid contamination). Crediting points here creates a "
        "critical vulnerability where residents receive points for unverified debris or non-PET items.",
        bold_lead="Critical Defect 1 (Premature Account Crediting): "
    )
    add_bullet(
        doc,
        "The diagram shows the Camera -> Raspberry Pi 5 -> YOLOv8 model output feeding downward into the ESP32, and the Load Cell feeding into the ESP32, "
        "labeling the ESP32 as 'Receives category + weight data'. This fundamentally inverts the project's computing architecture. The Raspberry Pi 5 is the "
        "Central Edge Controller (the 'Brain'), whereas the ESP32 is merely a peripheral Hardware Sub-Controller. The HX711 load cell is physically wired to "
        "the ESP32, meaning the ESP32 reads raw weight and transmits it via UART serial up to the Raspberry Pi 5. The Raspberry Pi 5 already hosts the AI "
        "vision pipeline and should be the central point of synthesis where category and weight data are evaluated against fraud rules.",
        bold_lead="Critical Defect 2 (Reversed Data Convergence & Master/Slave Role Inversion): "
    )
    add_bullet(
        doc,
        "The IR/Photoelectric sensor is labeled 'Detects and counts bottles that pass through'. While the sensor tracks container movement into the cradle, "
        "final bottle counting must strictly be bound to accepted items. If an inserted container is later rejected, counting it at this intake junction would "
        "corrupt transaction telemetry.",
        bold_lead="Secondary Issue (Sensor Role Precision): "
    )
    add_image_with_caption(
        doc,
        "diagrams/diagram_4_intake_corrected.png",
        "Figure 1. Corrected Flowchart for Stage 1: Citizen Intake, Singulation, & Sensor Acquisition Pipeline",
        width=Inches(4.8)
    )

    # Diagram 3 Review
    add_header(doc, "2.2 Diagram 3 Audit: Sorting & Incentive Valuation Flow", level=2)
    add_para(
        doc,
        "Diagram 3 illustrates the decision-making branch and mechanical sorting mechanism that routes containers into either the internal storage "
        "bin or the reject retrieval tray.",
        bold_lead="Functional Scope: "
    )
    add_bullet(
        doc,
        "The sequence depicted is: ESP32 -> Fixed value table (on machine) -> Amount = Fixed value for category -> Accept/Reject Decision. "
        "Computing incentive values before making the acceptance decision is logically inverted. If an object is classified as non_pet or fails the load cell "
        "fraud threshold (e.g., filled with water or sand), it must be immediately diverted to the return tray with an applied credit of ₱0.00. Valuation logic "
        "should only execute within the successful 'Accept' branch.",
        bold_lead="Critical Defect 1 (Backwards Sequence of Valuation vs. Validation): "
    )
    add_bullet(
        doc,
        "The diagram begins with the ESP32 hosting the 'Fixed value table' and driving decision logic. In the JunkVend codebase, pricing tables (PAYOUT_RATES) "
        "and fraud tolerance matrices reside in config.py and state_machine.py on the Raspberry Pi 5. The ESP32 does not manage business logic or pricing models; "
        "it simply receives an actuation command ('ACCEPT' or 'REJECT') from the Raspberry Pi 5 over USB UART and sets the MG996R servo to the corresponding angle (135° or 45°).",
        bold_lead="Critical Defect 2 (Controller Misallocation): "
    )
    add_bullet(
        doc,
        "The label 'Servo/Solenoid gate' introduces ambiguity. The hardware bill of materials (BOM), circuit schematics, and firmware explicitly specify "
        "an MG996R metal-gear 180° servo motor. Solenoid actuators are not utilized.",
        bold_lead="Terminology Precision: "
    )
    add_image_with_caption(
        doc,
        "diagrams/diagram_3_sorting_corrected.png",
        "Figure 2. Corrected Flowchart for Stage 2: Sorting, Valuation, & Actuation Pipeline",
        width=Inches(4.8)
    )

    # Diagram 2 Review
    add_header(doc, "2.3 Diagram 2 Audit: System Architecture, Output, & Monitoring Overview", level=2)
    add_para(
        doc,
        "Diagram 2 provides a dual-column overview showing the bin fill level monitoring on the left and the transaction finalization pipeline on the right.",
        bold_lead="Functional Scope: "
    )
    add_bullet(
        doc,
        "The primary controller block is labeled 'ESP32 + Raspberry Pi 5 Finalizes transaction record'. While both microcontrollers participate in hardware execution, "
        "only the Raspberry Pi 5 finalizes transactions, calculates running resident balances, writes to the local SQLite offline cache, and pushes records to Supabase. "
        "The ESP32 does not interface with database layers.",
        bold_lead="Controller Role Clarification: "
    )
    add_bullet(
        doc,
        "On the left branch, the ESP32 is shown connecting directly via a dashed line to the 'Barangay Dashboard'. In the JunkVend system, the ESP32 has no direct "
        "network connection to the web dashboard. Instead, the ESP32 reads the JSN-SR04T ultrasonic distance sensor, transmits the reading over UART to the Raspberry Pi 5, "
        "which then updates the Supabase cloud table. The Barangay Dashboard receives this update via Supabase Realtime CDC (Change Data Capture).",
        bold_lead="Data Communication Pathway Defect: "
    )
    add_bullet(
        doc,
        "The display component is labeled 'LCD (Bottle, amount, balance & storage status)'. The JunkVend hardware specification includes a 7-inch capacitive touchscreen "
        "monitor connected via HDMI and USB to the Raspberry Pi 5 running an interactive Kiosk Web Application (HTML5/CSS3/JavaScript). Clarifying this avoids panel confusion "
        "regarding whether the system utilizes a simple alphanumeric 16x2 LCD or a graphical touchscreen interface.",
        bold_lead="Display Output Specification: "
    )
    add_image_with_caption(
        doc,
        "diagrams/diagram_2_architecture_corrected.png",
        "Figure 3. Corrected Diagram for Output Distribution & Cloud Telemetry Overview",
        width=Inches(5.4)
    )

    # Diagram 1 Review
    add_header(doc, "2.4 Diagram 1 Audit: Storage Threshold Reached & Waste Collection Loop", level=2)
    add_para(
        doc,
        "Diagram 1 details the operational response when the internal 60-liter storage compartment reaches its physical volumetric threshold. "
        "This is the most structurally sound diagram among the four, with only minor enhancements required for technical completeness.",
        bold_lead="Functional Scope: "
    )
    add_bullet(
        doc,
        "The notification is labeled solely as 'via Barangay Dashboard'. While the dashboard visually indicates bin capacity, the JunkVend architecture specifically integrates "
        "the Semaphore SMS API to transmit automated cellular SMS dispatches directly to designated Barangay Culiat collection personnel. This ensures timely emptying even when "
        "personnel are not actively monitoring desktop web interfaces.",
        bold_lead="Enhancement 1 (Cellular SMS Dispatch Integration): "
    )
    add_bullet(
        doc,
        "The flowchart terminates abruptly at 'Collects PET bottles / Empties the storage compartment'. In process engineering, maintenance cycles must form a closed loop. "
        "An arrow should cycle back to the top showing that once the bin is emptied, the ultrasonic sensor detects an increased clearance distance, resetting the machine state to "
        "'Ready / Normal Operation' on both the kiosk and the dashboard.",
        bold_lead="Enhancement 2 (Closed-Loop Operational Reset): "
    )
    add_image_with_caption(
        doc,
        "diagrams/diagram_1_storage_loop_corrected.png",
        "Figure 4. Corrected Flowchart for Maintenance Cycle & Storage Servicing Closed Loop",
        width=Inches(4.8)
    )

    # -------------------------------------------------------------------------
    # 3. COMPARISON TABLE OF DEFECTS AND CORRECTIONS
    # -------------------------------------------------------------------------
    add_header(doc, "3. Summary Comparison Table: Current vs. Corrected Implementation", level=1)
    add_para(
        doc,
        "Table 1 outlines the direct discrepancies identified across all four diagrams alongside the required technical corrections.",
        bold_lead="Audit Matrix: "
    )

    headers = ["Diagram", "Current Element / Flow", "Identified Technical Flaw", "Corrected Engineering Implementation"]
    table_data = [
        [
            "Diagram 4\n(Intake)",
            "Arrow from 'Load bottles' to 'Update balance and history'",
            "Premature ledger crediting prior to container singulation, inspection, and fraud verification.",
            "Remove box from Stage 1 entirely. Move account credit step to Stage 3 after the bottle is successfully accepted."
        ],
        [
            "Diagram 4\n(Intake)",
            "Camera and Load Cell outputs both converge downward into ESP32",
            "Inverts system hierarchy; treats peripheral sub-controller as central decision engine instead of RPi 5.",
            "Load cell connects to ESP32; ESP32 streams weight to RPi 5. Camera feeds RPi 5. Both data streams synthesize in RPi 5."
        ],
        [
            "Diagram 3\n(Sorting)",
            "Fixed value lookup occurs BEFORE the Accept/Reject decision gate",
            "Illogical workflow; non-PET and fraudulent items are assigned financial values prior to rejection.",
            "Evaluate Accept/Reject first. If Rejected -> Divert to tray (₱0.00). If Accepted -> Query pricing table and credit account."
        ],
        [
            "Diagram 3\n(Sorting)",
            "ESP32 hosts the 'Fixed value table' and performs sorting evaluation",
            "Misallocates cloud/pricing configurations to a 32-bit microcontroller without persistent database sync.",
            "Raspberry Pi 5 manages pricing tables and decision logic. RPi 5 issues 'ACCEPT' or 'REJECT' command to ESP32 servo."
        ],
        [
            "Diagram 2\n(Architecture)",
            "'ESP32 + Raspberry Pi 5 Finalizes transaction record'",
            "Implies shared database management. ESP32 lacks network connectivity and database client modules.",
            "Raspberry Pi 5 exclusively finalizes transactions, updates Supabase cloud DB, and manages local SQLite offline cache."
        ],
        [
            "Diagram 2\n(Architecture)",
            "ESP32 dashed line directly to Barangay Dashboard",
            "ESP32 has no direct route to the web dashboard; telemetry must flow through the central gateway.",
            "Ultrasonic -> ESP32 -> Serial UART -> Raspberry Pi 5 -> Supabase Cloud DB -> Realtime push to Barangay Dashboard."
        ],
        [
            "Diagram 1\n(Collection)",
            "Notification sent only via Barangay Dashboard; flow ends at collection",
            "Omits automated Semaphore SMS alerts and lacks a closed-loop system reset following bin servicing.",
            "Add automated SMS alert via Semaphore API to collector's mobile phone; loop back to top: ultrasonic detects empty bin -> reset state."
        ]
    ]
    col_widths = [Inches(1.1), Inches(1.8), Inches(1.8), Inches(2.3)]
    add_styled_table(doc, headers, table_data, col_widths, align_left_cols=[1, 2, 3])

    # -------------------------------------------------------------------------
    # 4. MASTER END-TO-END SYSTEM PIPELINE (THE CORRECT ARCHITECTURE)
    # -------------------------------------------------------------------------
    add_header(doc, "4. Master End-to-End System Architecture (Corrected Pipeline)", level=1)
    add_para(
        doc,
        "To ensure complete architectural coherence across your manuscript and presentation slides, the JunkVend transaction lifecycle "
        "is structured into four sequential stages, supplemented by an asynchronous maintenance monitoring loop.",
        bold_lead="System Decomposition: "
    )
    add_image_with_caption(
        doc,
        "diagrams/master_system_block_diagram.png",
        "Figure 5. JunkVend Master Hardware & Functional Block Diagram",
        width=Inches(6.2)
    )

    add_header(doc, "Stage 1: Resident Authentication & Bottle Ingestion", level=2)
    add_bullet(doc, "Resident presents QC QCitizen ID card or mobile QR code to the GM65 optical scanner.", bold_lead="Step 1.1 (Scan QCitizen ID): ")
    add_bullet(doc, "Raspberry Pi 5 decodes the string, queries Supabase (or local SQLite if offline), greets resident on the Kiosk Touchscreen, and retrieves active balance.", bold_lead="Step 1.2 (Account Verification): ")
    add_bullet(doc, "Resident deposits one or more PET bottles into the intake hopper.", bold_lead="Step 1.3 (Bottle Insertion): ")
    add_bullet(doc, "12V DC gear motor (via L298N driver controlled by ESP32) drives the singulation mechanism to feed a single bottle into the inspection cradle.", bold_lead="Step 1.4 (Mechanical Singulation): ")
    add_bullet(doc, "E18-D80NK infrared photoelectric sensor detects bottle arrival in the cradle and alerts the RPi 5 over UART Serial.", bold_lead="Step 1.5 (Cradle Presence Trigger): ")

    add_header(doc, "Stage 2: Multi-Sensor Inspection & Anti-Fraud Evaluation", level=2)
    add_bullet(doc, "Raspberry Pi Camera Module 3 captures high-resolution imagery under internal diffused LED lighting.", bold_lead="Step 2.1 (Optical Acquisition): ")
    add_bullet(doc, "Raspberry Pi 5 executes Ultralytics YOLOv8n-cls (ONNX format) to determine container category (pet_small, pet_medium, pet_large, or non_pet) and confidence score.", bold_lead="Step 2.2 (AI Image Classification): ")
    add_bullet(doc, "5kg load cell with HX711 24-bit ADC measures the weight in grams; ESP32 transmits the weight reading to RPi 5 via UART Serial.", bold_lead="Step 2.3 (Weight Acquisition): ")
    add_bullet(doc, "Raspberry Pi 5 checks whether: (a) AI confidence >= 85%, (b) object is verified PET, and (c) weight falls within strict empty-bottle tolerance thresholds (e.g., 10g-20g for small, 16g-30g for medium, 28g-50g for large).", bold_lead="Step 2.4 (Synthesis & Fraud Validation): ")

    add_header(doc, "Stage 3: Actuator Routing & Incentive Calculation", level=2)
    add_bullet(doc, "Raspberry Pi 5 sends command '{\"cmd\":\"REJECT\"}' to ESP32 -> MG996R servo rotates to 45° -> Bottle returned to resident -> Kiosk displays rejection reason (e.g., 'Liquid detected' or 'Non-PET object') -> Credit = ₱0.00.", bold_lead="Step 3.1a (Decision: REJECT): ")
    add_bullet(doc, "Raspberry Pi 5 sends command '{\"cmd\":\"ACCEPT\"}' to ESP32 -> MG996R servo rotates to 135° -> Bottle drops into internal 60L storage compartment.", bold_lead="Step 3.1b (Decision: ACCEPT): ")
    add_bullet(doc, "Raspberry Pi 5 queries the internal payout table (PAYOUT_RATES) based on classified category (e.g., ₱0.50 for Small, ₱1.00 for Medium, ₱1.50 for Large).", bold_lead="Step 3.2 (Incentive Valuation): ")
    add_bullet(doc, "Raspberry Pi 5 updates the resident ledger in Supabase, increments cumulative point balance, and records the itemized transaction.", bold_lead="Step 3.3 (Ledger Finalization): ")

    add_header(doc, "Stage 4: User Output & Physical/Digital Proof of Deposit", level=2)
    add_bullet(doc, "Kiosk UI displays real-time congratulatory animation, earned points, and updated balance.", bold_lead="Step 4.1 (Kiosk Touchscreen Rendering): ")
    add_bullet(doc, "Embedded 58mm thermal receipt printer (CSN-A2) prints official voucher containing transaction reference code, citizen ID, timestamp, item count, and points earned.", bold_lead="Step 4.2 (Thermal Receipt Generation): ")
    add_bullet(doc, "Supabase Realtime pushes live transaction metrics to the Barangay Culiat Admin Dashboard.", bold_lead="Step 4.3 (Cloud Dashboard Sync): ")

    add_header(doc, "Stage 5: Autonomous Bin Capacity Telemetry & Maintenance Cycle", level=2)
    add_bullet(doc, "JSN-SR04T waterproof ultrasonic sensor continuously monitors clearance distance to accumulated containers; ESP32 reads echo time.", bold_lead="Step 5.1 (Bin Fill Monitoring): ")
    add_bullet(doc, "ESP32 transmits distance data to RPi 5 -> RPi 5 computes capacity percentage: (1 - distance / bin_depth) * 100.", bold_lead="Step 5.2 (Capacity Calculation): ")
    add_bullet(doc, "When fill level exceeds alert threshold (85% and 100%), RPi 5 triggers automated SMS alert via Semaphore API to Barangay Culiat collector's mobile device and updates Admin Dashboard indicator.", bold_lead="Step 5.3 (Automated Dispatch): ")
    add_bullet(doc, "Authorized waste collector arrives at MATA Compound kiosk and empties the 60L bin.", bold_lead="Step 5.4 (Physical Collection): ")
    add_bullet(doc, "Ultrasonic sensor detects cleared clearance distance -> RPi 5 clears alert badge on dashboard and resets kiosk storage status to 'Normal / Ready'.", bold_lead="Step 5.5 (Operational Reset Loop): ")

    # -------------------------------------------------------------------------
    # 5. STEP-BY-STEP CANVA / DRAW.IO REVISION SPECIFICATIONS
    # -------------------------------------------------------------------------
    add_header(doc, "5. Exact Redesign Guidelines for Presentation Graphics", level=1)
    add_para(
        doc,
        "When updating your presentation slides in Canva, Microsoft Visio, or draw.io, use the following standardized block sequences "
        "to ensure 100% compliance with your system architecture.",
        bold_lead="Graphic Layout Instructions: "
    )

    add_header(doc, "Redesigning Diagram 4 (Intake & Singulation)", level=2)
    add_bullet(doc, "Block 1 [Blue]: 'Scan QCitizen ID' -> GM65 Scanner reads barcode/QR.", bold_lead="Node 1: ")
    add_bullet(doc, "Block 2 [Grey]: 'Citizen Account Verified' -> RPi 5 links account & fetches current balance via Supabase.", bold_lead="Node 2: ")
    add_bullet(doc, "Block 3 [Grey]: 'Load Bottles into Hopper' -> Resident deposits PET bottles.", bold_lead="Node 3: ")
    add_bullet(doc, "CRITICAL: Delete the red 'Update balance and history' box that connects to this node.", bold_lead="Rule 3.1: ")
    add_bullet(doc, "Block 4 [Blue]: 'DC Gear Motor + Driver (L298N)' -> Singulates and releases one bottle at a time.", bold_lead="Node 4: ")
    add_bullet(doc, "Block 5 [Blue]: 'E18-D80NK IR Sensor' -> Detects bottle arrival in inspection cradle.", bold_lead="Node 5: ")
    add_bullet(doc, "Branch Left: 'RPi Camera Module 3' -> 'Raspberry Pi 5' -> 'YOLOv8 ONNX Model' (Classifies bottle size/material).", bold_lead="Node 6A: ")
    add_bullet(doc, "Branch Right: 'Load Cell + HX711 ADC' -> 'ESP32 Sub-Controller' (Measures weight in grams).", bold_lead="Node 6B: ")
    add_bullet(doc, "Convergence: Arrow from Node 6A and Arrow from Node 6B BOTH point to 'Raspberry Pi 5 Central Brain' (Synthesizes AI category + weight data).", bold_lead="Node 7: ")

    add_header(doc, "Redesigning Diagram 3 (Sorting & Valuation)", level=2)
    add_bullet(doc, "Block 1 [Blue]: 'Raspberry Pi 5' -> Evaluates AI Category + Measured Weight against anti-fraud rules.", bold_lead="Node 1: ")
    add_bullet(doc, "Block 2 [Diamond/Decision]: 'Valid PET & Weight Within Threshold?' -> Decision Gate.", bold_lead="Node 2: ")
    add_bullet(doc, "Branch NO [Reject]: 'RPi sends REJECT cmd to ESP32' -> 'MG996R Servo Gate (45°)' -> 'Reject / Return Tray' (Credit = ₱0.00).", bold_lead="Node 3A: ")
    add_bullet(doc, "Branch YES [Accept]: 'RPi sends ACCEPT cmd to ESP32' -> 'MG996R Servo Gate (135°)' -> 'PET Storage Compartment'.", bold_lead="Node 3B: ")
    add_bullet(doc, "Follow-up on Accept: Arrow from Storage Compartment points to 'Fixed Value Table (on RPi 5)' -> 'Amount = Fixed value for category (₱0.50 - ₱1.50)'.", bold_lead="Node 4: ")
    add_bullet(doc, "Final Block: 'Update Citizen Ledger & Cloud Database' (Transfers to Stage 4).", bold_lead="Node 5: ")

    add_header(doc, "Redesigning Diagram 2 (Output & Architecture Overview)", level=2)
    add_bullet(doc, "Top Block [Blue]: 'Raspberry Pi 5 Central Controller' -> Finalizes transaction record.", bold_lead="Node 1: ")
    add_bullet(doc, "Branch 1 [Blue]: 'Kiosk Touchscreen (7-inch)' -> Displays bottle type, credit earned, new balance, and storage status.", bold_lead="Node 2A: ")
    add_bullet(doc, "Branch 2 [Blue]: 'Thermal Receipt Printer (58mm)' -> Prints physical transaction voucher with QR reference.", bold_lead="Node 2B: ")
    add_bullet(doc, "Branch 3 [Green]: 'Supabase Cloud Database (PostgreSQL)' -> Securely persists transaction ledger.", bold_lead="Node 2C: ")
    add_bullet(doc, "Cloud Outputs: Supabase syncs with 'Citizen Dashboard (Mobile/Web)' and 'Barangay Culiat Admin Dashboard'.", bold_lead="Node 3: ")
    add_bullet(doc, "Left Telemetry Column: 'Ultrasonic Sensor' -> 'ESP32' -> 'UART Serial' -> 'Raspberry Pi 5' -> 'Supabase / Semaphore SMS' -> 'Barangay Dashboard'.", bold_lead="Node 4: ")

    add_header(doc, "Redesigning Diagram 1 (Maintenance & Collection Loop)", level=2)
    add_bullet(doc, "Block 1 [Yellow]: 'Storage Threshold Reached (85% / 100%)' -> Measured via JSN-SR04T Ultrasonic Sensor + ESP32/RPi 5.", bold_lead="Node 1: ")
    add_bullet(doc, "Block 2 [Grey]: 'Automated Notifications Dispatched' -> Dual notification: (a) Barangay Culiat Admin Dashboard alert, (b) Semaphore Cellular SMS.", bold_lead="Node 2: ")
    add_bullet(doc, "Block 3 [Orange]: 'Barangay Culiat Personnel' -> Authorized waste collector receives SMS alert (Service area: MATA Compound only).", bold_lead="Node 3: ")
    add_bullet(doc, "Block 4 [Orange]: 'Collects PET Bottles' -> Unlocks cabinet hatch and empties 60L internal storage compartment.", bold_lead="Node 4: ")
    add_bullet(doc, "Loop Arrow [Green]: Arrow drawn from Block 4 curving back to Block 1: 'Bin clearance detected -> Status resets to Normal / Ready'.", bold_lead="Node 5: ")

    # Save document
    doc.save(output_filename)
    print(f"[SUCCESS] Document successfully generated and saved to: {output_filename}")

if __name__ == "__main__":
    generate_review_docx("JunkVend_Flowcharts_Technical_Audit_and_Corrections.docx")
