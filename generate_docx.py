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

def set_cell_margins(cell, top=80, bottom=80, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        f'  <w:left w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        f'  <w:right w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def build_docx(filename):
    doc = Document()

    # Set page margins to 1 inch
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.different_first_page_header_footer = False

    # Set default style font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    font.color.rgb = RGBColor(0, 0, 0)

    # 1. Main Headings
    h1 = doc.add_paragraph()
    h1.paragraph_format.space_before = Pt(0)
    h1.paragraph_format.space_after = Pt(2)
    h1.paragraph_format.line_spacing = 1.15
    run1 = h1.add_run('5. Planned Tools and Components')
    run1.bold = True
    run1.font.size = Pt(12)
    run1.font.name = 'Times New Roman'

    h2 = doc.add_paragraph()
    h2.paragraph_format.space_before = Pt(0)
    h2.paragraph_format.space_after = Pt(8)
    h2.paragraph_format.line_spacing = 1.15
    run2 = h2.add_run('5.2 Software Requirements')
    run2.bold = True
    run2.font.size = Pt(12)
    run2.font.name = 'Times New Roman'

    # 2. Introductory Paragraph
    p_intro = doc.add_paragraph()
    p_intro.paragraph_format.first_line_indent = Inches(0.5)
    p_intro.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_intro.paragraph_format.line_spacing = 1.35
    p_intro.paragraph_format.space_after = Pt(10)
    r_intro = p_intro.add_run(
        'This section lists the software components, development tools, programming languages, '
        'and cloud platforms needed to build JunkVend, the IoT-based smart PET bottle collection '
        'and recycling management system for MATA Compound, Barangay Culiat, Quezon City. '
        'Table 2 summarizes the components, their types or categories, and their specifications or '
        'use. The purpose of the major components is explained after the table.'
    )
    r_intro.font.name = 'Times New Roman'

    # 3. Table Caption
    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    r_cap = p_cap.add_run('Table 2. Software Components of JunkVend')
    r_cap.italic = True
    r_cap.font.name = 'Times New Roman'
    r_cap.font.size = Pt(11)

    # 4. Table Construction
    # Table data: tuples of (num, component, type_license, spec_use)
    # If num is None, it is a category header row
    table_data = [
        # Category 1
        (None, 'Development Tools and IDEs', '', ''),
        ('1', 'Arduino IDE', 'Open-source IDE', 'Version 2.x; develops, compiles, and flashes firmware to the ESP32 microcontroller'),
        ('2', 'Visual Studio Code', 'Source-code editor', 'Multi-language IDE for Python backend, Kiosk UI, and web dashboard development'),
        # Category 2
        (None, 'Programming Languages and Runtimes', '', ''),
        ('3', 'Python', 'Programming language', 'Version 3.10+; runs state machine, AI inference, serial communications, and cloud sync on RPi 5'),
        ('4', 'C / C++', 'Programming language', 'Embedded C++ for ESP32 real-time sensor polling, interrupt handling, and PWM servo control'),
        ('5', 'JavaScript, HTML5, CSS3', 'Web frontend stack', 'ES6+; builds the interactive on-machine Kiosk UI and the Barangay Admin Web Dashboard'),
        ('6', 'SQL', 'Query language', 'PostgreSQL dialect; defines database schema, transactional ledgers, and reward queries'),
        # Category 3
        (None, 'Operating Systems', '', ''),
        ('7', 'Raspberry Pi OS', 'Linux OS (Debian)', '64-bit; provides the multitasking operating system for the Raspberry Pi 5 single-board computer'),
        # Category 4
        (None, 'Computer Vision and Machine Learning', '', ''),
        ('8', 'Ultralytics YOLOv8 (ONNX format)', 'Neural network model', 'YOLOv8n-cls; classifies bottles into pet_small, pet_medium, pet_large, and non_pet'),
        ('9', 'ONNX Runtime', 'Inference engine', 'Cross-platform runtime executing AI inference on the Raspberry Pi 5 CPU within 20–30 ms'),
        ('10', 'OpenCV', 'Vision library', 'Python cv2; handles frame acquisition, image preprocessing, resizing, and normalization'),
        # Category 5
        (None, 'Databases and Data Management', '', ''),
        ('11', 'Supabase (Cloud PostgreSQL)', 'Managed cloud BaaS', 'Relational cloud database storing citizen records, transaction ledgers, and machine telemetry'),
        ('12', 'SQLite', 'Embedded database', 'Local edge database on RPi 5 providing offline transaction caching when internet is unavailable'),
        # Category 6
        (None, 'Web Applications and User Interfaces', '', ''),
        ('13', 'On-Machine Kiosk Web App', 'Client-side web app', 'Touchscreen interface guiding residents through ID scan, bottle insertion, and point redemption'),
        ('14', 'Barangay Admin Dashboard', 'Responsive web app', 'Web portal for barangay officials to monitor bin fill level, collection logs, and analytics'),
        # Category 7
        (None, 'IoT Communication and Protocols', '', ''),
        ('15', 'PySerial & ArduinoJson', 'Communication libraries', 'Handles two-way JSON packet exchange over USB UART Serial (115200 baud) between RPi and ESP32'),
        ('16', 'WebSockets', 'Network protocol', 'Delivers instantaneous, low-latency UI state sync between Python backend and the Kiosk frontend'),
        ('17', 'Supabase Realtime', 'WebSocket CDC protocol', 'Pushes database row changes directly to the admin dashboard without periodic HTTP polling'),
        # Category 8
        (None, 'Cloud Services and External APIs', '', ''),
        ('18', 'Semaphore SMS API', 'Cellular SMS gateway', 'Philippine SMS API sending automated bin-full dispatch alerts to barangay collection personnel'),
        # Category 9
        (None, 'Simulation, CAD, and Testing Tools', '', ''),
        ('19', 'Autodesk Fusion 360 / SolidWorks', '3D CAD software', 'Models 3D bottle cradle, mechanical diverter gate, sensor brackets, and physical kiosk frame'),
        ('20', 'Fritzing / Wokwi', 'Circuit simulator', 'Simulates schematic wiring, pin assignments, logic level shifting, and power distribution'),
        ('21', 'Hardware Mock Simulator', 'Python testing module', 'Emulates sensor data, camera frames, and serial packets for headless testing without hardware'),
    ]

    col_widths = [Inches(0.45), Inches(2.0), Inches(1.55), Inches(2.5)]
    table = doc.add_table(rows=0, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    # Header Row
    header_tr = table.add_row()
    headers = ['No.', 'Component', 'Type / License', 'Specification / Use']
    for idx, text in enumerate(headers):
        cell = header_tr.cells[idx]
        cell.width = col_widths[idx]
        set_cell_background(cell, 'F2F2F2')
        set_cell_margins(cell, top=70, bottom=70, left=90, right=90)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10)

    for item in table_data:
        row = table.add_row()
        if item[0] is None:
            # Category Header row (Merge 4 cells)
            a = row.cells[0]
            b = row.cells[1]
            c = row.cells[2]
            d = row.cells[3]
            a.merge(b).merge(c).merge(d)
            set_cell_background(a, 'EAEAEA')
            set_cell_margins(a, top=60, bottom=60, left=90, right=90)
            p = a.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(item[1])
            r.bold = True
            r.font.name = 'Times New Roman'
            r.font.size = Pt(10)
        else:
            for idx in range(4):
                cell = row.cells[idx]
                cell.width = col_widths[idx]
                set_cell_margins(cell, top=55, bottom=55, left=80, right=80)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.15
                r = p.add_run(item[idx])
                r.font.name = 'Times New Roman'
                r.font.size = Pt(9.5)

    # 5. Section Heading: Purpose of the Major Components
    p_purpose_title = doc.add_paragraph()
    p_purpose_title.paragraph_format.space_before = Pt(16)
    p_purpose_title.paragraph_format.space_after = Pt(6)
    r_pt = p_purpose_title.add_run('Purpose of the Major Components')
    r_pt.bold = True
    r_pt.italic = True
    r_pt.font.name = 'Times New Roman'
    r_pt.font.size = Pt(12)

    purpose_paragraphs = [
        (
            'Development tools and IDEs.',
            ' The Arduino Integrated Development Environment (IDE) is used to author, compile, and upload '
            'embedded C/C++ firmware to the ESP32 microcontroller board. It provides a serial monitor and '
            'serial plotter for debugging sensor readings and calibrating the load cell and servo angles '
            '(Arduino, n.d.). Visual Studio Code (VS Code) serves as the primary development environment '
            'for the Raspberry Pi Python controller software, the computer vision pipeline, the kiosk '
            'touchscreen interface, and the remote web dashboard.'
        ),
        (
            'Programming languages and runtimes.',
            ' Python 3 serves as the core programming language on the Raspberry Pi 5. It coordinates '
            'the finite state machine, captures frames from the camera, executes machine learning inference, '
            'reads barcode scanner input, communicates over serial with the ESP32, formats receipt printing, '
            'and synchronizes transactions with the cloud database (Python Software Foundation, n.d.). '
            'C/C++ runs directly on the ESP32 microcontroller to execute deterministic, real-time tasks '
            'including reading digital and analog sensors (HX711 load cell, E18-D80NK infrared sensor, '
            'and JSN-SR04T ultrasonic sensor) and driving the 50 Hz PWM signal for the sorting servo motor. '
            'JavaScript, HTML5, and CSS3 are utilized to build both the on-machine touchscreen kiosk interface '
            'and the Barangay Admin Dashboard, ensuring a responsive and visually dynamic presentation '
            'for citizens and administrators. Structured Query Language (SQL) defines the relational schema, '
            'constraints, stored procedures, and analytical aggregation queries within the PostgreSQL database.'
        ),
        (
            'Operating system.',
            ' Raspberry Pi OS (64-bit) serves as the host operating system for the Raspberry Pi 5. Based '
            'on Debian Linux, it provides a stable multi-threaded environment capable of hosting background '
            'system services, managing USB peripherals, and running hardware-accelerated graphics for the '
            'kiosk touchscreen display (Raspberry Pi Ltd, n.d.).'
        ),
        (
            'Computer vision and machine learning.',
            ' Ultralytics YOLOv8 (specifically the lightweight YOLOv8n-cls classification architecture) '
            'is trained to inspect inserted containers and categorize them into small PET (250–350 ml), '
            'medium PET (500–600 ml), large PET (1.0–1.5 L), and non-PET objects (Jocher et al., 2023). '
            'To maximize execution efficiency on embedded hardware, the trained PyTorch model is converted '
            'to the Open Neural Network Exchange (ONNX) format. ONNX Runtime executes the model on the '
            'quad-core ARM Cortex-A76 processor of the Raspberry Pi 5, achieving inference latencies '
            'between 20 and 30 ms per frame without requiring an external graphics processing unit '
            '(Microsoft, n.d.). OpenCV (Open Source Computer Vision Library) is employed to acquire '
            'video frames from the camera, crop the bottle cradle region of interest, resize inputs to '
            'the expected model dimensions, and apply color space conversions (Bradski, 2000).'
        ),
        (
            'Database and data management.',
            ' Supabase provides the centralized cloud database infrastructure powered by PostgreSQL. '
            'It stores resident account profiles associated with QCitizen ID barcode hashes, user point '
            'balances, comprehensive transaction ledgers, and machine telemetry logs (Supabase, n.d.). '
            'To safeguard system reliability against localized internet outages at MATA Compound, an '
            'embedded SQLite database runs locally on the Raspberry Pi 5. Transactions occurring during '
            'network downtime are cached locally and synchronized with Supabase once internet access '
            'is re-established.'
        ),
        (
            'Web applications and user interfaces.',
            ' The On-Machine Kiosk Web Application functions as the primary human-machine interface '
            '(HMI) on the kiosk touchscreen. It provides visual instructions, guides residents through '
            'scanning their QCitizen ID, shows real-time bottle acceptance animations, and displays '
            'earned points. The Barangay Admin Dashboard is a responsive web application designed for '
            'Barangay Culiat officials and waste management supervisors. It presents real-time data '
            'visualizers indicating bin fill levels, cumulative plastic weight collected, citizen '
            'incentive distributions, and preventive maintenance notifications.'
        ),
        (
            'IoT communication and cloud services.',
            ' The Raspberry Pi 5 and ESP32 exchange structured JSON command and telemetry packets '
            'over a USB UART serial connection at 115,200 baud using the PySerial and ArduinoJson '
            'libraries (Benoit, n.d.). Local WebSockets maintain zero-latency state synchronization '
            'between the Python backend and the browser-based kiosk interface. Supabase Realtime '
            'utilizes PostgreSQL Change Data Capture (CDC) to push bin level and transaction updates '
            'to the web dashboard instantly. The Semaphore SMS API is integrated into the backend to '
            'send automated SMS notifications to designated barangay waste collection personnel when '
            'the ultrasonic sensor detects that the internal storage bin has reached 85% and 100% '
            'capacity (Semaphore, n.d.).'
        ),
        (
            'Simulation, CAD, and testing tools.',
            ' Autodesk Fusion 360 is utilized to create three-dimensional parametric models of the '
            'physical vending machine enclosure, the 3D-printable bottle cradle, servo mounting brackets, '
            'and the two-way diverter chute (Autodesk, n.d.). Fritzing and Wokwi are used to draft '
            'electrical schematics, plan GPIO pin assignments, and simulate logic level shifting between '
            '5 V sensors and the 3.3 V ESP32. A software-based Hardware Mock Simulator module built '
            'with Python allows full testing of the state machine, user interfaces, and database '
            'integrations on development laptops prior to physical assembly.'
        )
    ]

    for lead, body in purpose_paragraphs:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Inches(0.5)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.35
        p.paragraph_format.space_after = Pt(8)
        r_lead = p.add_run(lead)
        r_lead.bold = True
        r_lead.font.name = 'Times New Roman'
        r_body = p.add_run(body)
        r_body.font.name = 'Times New Roman'

    # 6. Page Break for References
    doc.add_page_break()

    # 7. References Section
    p_ref_title = doc.add_paragraph()
    p_ref_title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ref_title.paragraph_format.space_before = Pt(12)
    p_ref_title.paragraph_format.space_after = Pt(14)
    r_rt = p_ref_title.add_run('References')
    r_rt.bold = True
    r_rt.font.name = 'Times New Roman'
    r_rt.font.size = Pt(12)

    references = [
        "Arduino. (n.d.). Arduino IDE 2.0 [Software]. https://www.arduino.cc/en/software",
        "Autodesk. (n.d.). Fusion 360 [CAD software]. https://www.autodesk.com/products/fusion-360/",
        "Benoit, B. (n.d.). ArduinoJson: Efficient JSON library for embedded C++ (Version 6.x) [Software library]. https://arduinojson.org/ ",
        "Bradski, G. (2000). The OpenCV Library. Dr. Dobb's Journal of Software Tools. https://opencv.org/",
        "Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8 (Version 8.0.0) [Software]. https://github.com/ultralytics/ultralytics",
        "Microsoft. (n.d.). ONNX Runtime: Cross-platform, high performance ML inferencing and training accelerator [Software]. https://onnxruntime.ai/",
        "Python Software Foundation. (n.d.). Python language reference (Version 3.10) [Software]. https://www.python.org/",
        "Raspberry Pi Ltd. (n.d.). Raspberry Pi OS [Operating system]. https://www.raspberrypi.com/software/",
        "Semaphore. (n.d.). Semaphore SMS API documentation [API service]. https://semaphore.co/docs",
        "Supabase. (n.d.). Supabase: The open source Firebase alternative [Platform]. https://supabase.com/docs"
    ]

    for ref in references:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(ref)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)

    doc.save(filename)
    print(f"Saved: {filename}")

if __name__ == '__main__':
    build_docx('c:/Users/jcuba/Documents/antigravity/JunkVend/JunkVend_5.2_Software_Manuales-Robles.docx')
    build_docx('c:/Users/jcuba/Documents/antigravity/JunkVend/JunkVend_5.2_Software_Requirements.docx')
