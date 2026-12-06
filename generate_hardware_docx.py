import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=70, bottom=70, left=90, right=90):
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

def build_hardware_docx(filename):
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
    run2 = h2.add_run('5.1 Hardware Requirements')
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
        'This section lists the hardware components needed to build JunkVend, the '
        'IoT-based smart PET bottle collection and recycling management system for MATA '
        'Compound, Barangay Culiat, Quezon City. Table 1 summarizes the components, their '
        'quantities, and their specifications. The purpose of the major components is explained '
        'after the table.'
    )
    r_intro.font.name = 'Times New Roman'

    # 3. Table Caption
    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    r_cap = p_cap.add_run('Table 1. Hardware Components of JunkVend')
    r_cap.italic = True
    r_cap.font.name = 'Times New Roman'
    r_cap.font.size = Pt(11)

    # 4. Table Construction
    table_data = [
        # Category 1
        (None, 'Controllers and Processing', '', ''),
        ('1', 'Raspberry Pi 5 (with active cooler)', '1', '8 GB RAM; runs the bottle classification model, kiosk UI, and Wi-Fi/cloud communication'),
        ('2', 'ESP32 development board', '1', 'Dual-core, built-in Wi-Fi; controls real-time sensors and motors over UART'),
        ('3', 'microSD card', '1', '32 GB or higher, Class 10; stores the 64-bit OS, AI model, and local offline database'),
        # Category 2
        (None, 'Sensors and Input', '', ''),
        ('4', 'Camera module', '1', 'Pi Camera Module 3 (PDAF autofocus) or USB webcam; captures bottle images for AI inspection'),
        ('5', 'IR/photoelectric sensor', '1', 'E18-D80NK adjustable optical sensor; detects the bottle in the processing cradle'),
        ('6', 'Load cell with HX711 amplifier', '1', '1–5 kg range bar load cell; measures bottle weight to detect liquid fraud and non-empty items'),
        ('7', 'Ultrasonic sensor', '1', 'JSN-SR04T waterproof sensor; measures storage fill level to prevent bin overflow'),
        ('8', 'QR code scanner module', '1', 'GM65 1D/2D module; reads the resident QCitizen ID barcode/QR code instantly'),
        ('9', 'LED lighting strip', '1', 'White 12V/5V diffuse LED; ensures consistent illumination inside the imaging chamber'),
        # Category 3
        (None, 'Actuators and Mechanical Parts', '', ''),
        ('10', 'DC gear motor', '1', '12V high-torque motor; drives the bottle intake feeding/singulation mechanism'),
        ('11', 'Motor driver', '1', 'L298N or BTS7960 dual H-bridge; controls feeding motor speed and direction'),
        ('12', 'Servo motor', '1', 'MG996R metal-gear servo; operates the two-way mechanical reject/accept chute gate'),
        ('13', 'Input hopper, chute, and reject tray', '1 set', 'Custom 3D-printed/acrylic guides that direct bottles through the scan cradle'),
        ('14', 'Internal storage bin', '1', 'Holds accepted PET bottles with dedicated access hatch for barangay collectors'),
        ('15', 'Frame and enclosure', '1', 'Weather-resistant acrylic, plywood, or sheet metal kiosk housing with cooling vents'),
        # Category 4
        (None, 'Display and Output', '', ''),
        ('16', 'Touchscreen display / LCD', '1', '7" or 10.1" IPS capacitive touchscreen (or 20x4 I2C LCD); shows status, points, and step-by-step guidance'),
        ('17', 'Thermal receipt printer', '1', '58 mm embedded CSN-A2; prints transaction vouchers with points and reference barcodes'),
        ('18', 'Buzzer and LED indicators', '1 set', 'Provides instant audio and visual status cues for accepted, rejected, and full states'),
        # Category 5
        (None, 'Power and Wiring', '', ''),
        ('19', 'Power supply for Raspberry Pi 5', '1', '5V 5A USB-C (27W regulated step-down buck converter) to prevent CPU throttling'),
        ('20', '12V power supply', '1', '12V 10A (120W) industrial SMPS; supplies main power for motors, printer, and buck modules'),
        ('21', 'Buck converters', '2', 'XL4015 / LM2596 modules; step down 12V to isolated 6V (servo/printer) and 5V (ESP32/sensors)'),
        ('22', 'Logic level shifter', '1', '4-channel bi-directional module; safely converts 5V sensor signals to 3.3V for ESP32 GPIOs'),
        ('23', 'Fuse, power switch, emergency stop button', '1 set', 'IEC C14 5A fused inlet, rocker switch, and emergency stop button for electrical safety'),
        ('24', 'Breadboard, jumper wires, terminal blocks', '1 set', 'Screw terminal breakout shield, Dupont wires, and terminal blocks for modular connections'),
        ('25', 'Cable ties, heat shrink, and project box', '1 set', 'Spiral cable wrap, heat shrink, zip ties, and vented electronics enclosure box'),
    ]

    col_widths = [Inches(0.45), Inches(2.3), Inches(0.85), Inches(2.9)]
    table = doc.add_table(rows=0, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    # Header Row
    header_tr = table.add_row()
    headers = ['No.', 'Component', 'Quantity', 'Specification / Use']
    for idx, text in enumerate(headers):
        cell = header_tr.cells[idx]
        cell.width = col_widths[idx]
        set_cell_background(cell, 'F2F2F2')
        set_cell_margins(cell, top=70, bottom=70, left=90, right=90)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT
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
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT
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
            'Controllers and processing.',
            ' The Raspberry Pi 5 is the main processing unit. It runs the trained image classification model '
            'that decides whether a bottle is an accepted PET bottle and which category it belongs to (PET Small, '
            'PET Medium, or PET Large). It also handles Wi-Fi communication with the cloud database and dashboards. '
            'The board uses a 2.4 GHz quad-core Arm Cortex-A76 processor, has built-in dual-band Wi-Fi, and provides '
            'a 40-pin GPIO header and two camera connectors (Raspberry Pi Ltd, n.d.). The ESP32 serves as the '
            'microcontroller that reads the IR sensor, load cell, and ultrasonic sensor, drives the motor and servo, '
            'and exchanges data with the Raspberry Pi 5. The ESP32 is designed for IoT applications and integrates '
            'Wi-Fi and Bluetooth (Espressif Systems, n.d.). Using two controllers lets the ESP32 handle real-time '
            'sensor and motor control while the Raspberry Pi 5 handles the heavier image processing.'
        ),
        (
            'Sensors and input.',
            ' The camera module captures an image of each bottle, supported by an LED lighting strip so that '
            'images remain consistent under different room conditions. The IR or photoelectric sensor detects when '
            'a bottle enters the processing area so that the image capture and weighing happen at the correct moment. '
            'The load cell with HX711 amplifier measures the weight of each bottle, which is recorded in the '
            'transaction. The HX711 is a 24-bit analog-to-digital converter designed for weigh scales that connects '
            'directly to a load cell (Avia Semiconductor, n.d.). The ultrasonic sensor measures the distance to the '
            'bottles inside the storage bin to estimate the fill level and trigger a collection notification when '
            'the threshold is reached. The JSN-SR04T / HC-SR04 measures distances from 2 cm to 400 cm and operates '
            'at 5 V (ElecFreaks, n.d.), which is why a logic level shifter is needed before its echo signal reaches '
            'the 3.3 V ESP32 pins. The QR code scanner reads the resident\'s QCitizen ID to identify the account '
            'that will receive the earned amount.'
        ),
        (
            'Actuators and mechanical parts.',
            ' The DC gear motor, controlled by the motor driver, powers the feeding or singulation mechanism '
            'that separates the bottles so they can be inspected one at a time. The L298N motor driver is a dual '
            'full-bridge driver that can drive DC motors (STMicroelectronics, n.d.). The servo motor operates the '
            'reject chute gate, which sends accepted bottles to the storage bin and non-PET or unidentified objects '
            'to the reject tray. The hopper, chute, storage bin, and frame form the physical structure that guides '
            'and holds the bottles.'
        ),
        (
            'Display and output.',
            ' The touchscreen display (or I2C LCD) shows the bottle category, weight, the fixed value applied, '
            'the amount earned, and the storage status so the resident can follow each transaction. The thermal '
            'receipt printer provides a printed record of the transaction and the accumulated balance. The buzzer '
            'and LED indicators give quick audio and visual feedback for accepted, rejected, and full states.'
        ),
        (
            'Power and wiring.',
            ' The Raspberry Pi 5 requires a dedicated 5V 5A supply, while the motors and printer are powered '
            'by a separate 12V supply. Buck converters lower the voltage for the ESP32, sensors, and servo, and a '
            'logic level shifter protects the 3.3V pins from 5V signals. The fuse, power switch, and emergency stop '
            'button protect the users and the components, and the breadboard, jumper wires, and terminal blocks '
            'are used for prototyping and secure connections.'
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
        "Avia Semiconductor. (n.d.). HX711: 24-bit analog-to-digital converter (ADC) for weigh scales (Version 2.0) [Data sheet]. https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/hx711_english.pdf",
        "ElecFreaks. (n.d.). Ultrasonic ranging module HC-SR04 [Data sheet]. https://cse.unl.edu/~jfalkinburg/cse_courses/2019/236/HC-SR04.pdf",
        "Espressif Systems. (n.d.). ESP32 series datasheet (Version 3.8) [Data sheet]. https://www.espressif.com/en/support/download/documents",
        "Raspberry Pi Ltd. (n.d.). Raspberry Pi 5 [Product page]. https://www.raspberrypi.com/products/raspberry-pi-5/",
        "STMicroelectronics. (n.d.). L298: Dual full bridge driver [Product page]. https://www.st.com/en/motor-drivers/l298.html"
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
    build_hardware_docx('c:/Users/jcuba/Documents/antigravity/JunkVend/JunkVend_5.1_Hardware_Manuales-Robles.docx')
    build_hardware_docx('c:/Users/jcuba/Documents/antigravity/JunkVend/JunkVend_5.1_Hardware_Requirements.docx')
