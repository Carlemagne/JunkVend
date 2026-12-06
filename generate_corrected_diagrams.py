import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import os

# Create diagrams directory
os.makedirs("diagrams", exist_ok=True)

# Set global styles
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']

def draw_rounded_box(ax, x, y, w, h, text_title, text_sub="", bg_color="#EBF5FB", edge_color="#2980B9", title_color="#000000", sub_color="#333333", boxstyle="round,pad=0.2,rounding_size=0.15", title_fontsize=11, sub_fontsize=9.5, title_weight='bold'):
    box = FancyBboxPatch(
        (x - w/2, y - h/2), w, h,
        boxstyle=boxstyle,
        facecolor=bg_color,
        edgecolor=edge_color,
        linewidth=2,
        zorder=3
    )
    ax.add_patch(box)
    
    if text_sub:
        ax.text(x, y + h*0.14, text_title, ha='center', va='center', fontsize=title_fontsize, fontweight=title_weight, color=title_color, zorder=4)
        ax.text(x, y - h*0.2, text_sub, ha='center', va='center', fontsize=sub_fontsize, color=sub_color, zorder=4)
    else:
        ax.text(x, y, text_title, ha='center', va='center', fontsize=title_fontsize, fontweight=title_weight, color=title_color, zorder=4)

def draw_arrow(ax, start, end, style='->', color='#2C3E50', lw=2, linestyle='-', connectionstyle="arc3,rad=0", label="", label_pos=(0, 0), label_color="#2C3E50", label_fontsize=9.5):
    arrow = FancyArrowPatch(
        start, end,
        arrowstyle='-|>',
        mutation_scale=16,
        color=color,
        linewidth=lw,
        linestyle=linestyle,
        connectionstyle=connectionstyle,
        zorder=2
    )
    ax.add_patch(arrow)
    if label:
        lx = (start[0] + end[0]) / 2 + label_pos[0]
        ly = (start[1] + end[1]) / 2 + label_pos[1]
        ax.text(lx, ly, label, ha='center', va='center', fontsize=label_fontsize, fontweight='bold', color=label_color, zorder=5,
                bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.9))

# ==============================================================================
# 1. CORRECTED DIAGRAM 4: INTAKE, SINGULATION & SENSING (STAGE 1)
# ==============================================================================
def generate_diagram_4():
    fig, ax = plt.subplots(figsize=(10, 14), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.axis('off')

    # Color palette
    c_blue_bg = "#D4E6F1"
    c_blue_border = "#2980B9"
    c_gray_bg = "#EAEDED"
    c_gray_border = "#5D6D7E"
    c_green_bg = "#D5F5E3"
    c_green_border = "#27AE60"

    # Title
    ax.text(5, 13.5, "Stage 1: Citizen Intake, Singulation & Dual-Sensor Acquisition", 
            ha='center', va='center', fontsize=14, fontweight='bold', color="#1B4F72")

    # Nodes
    # 1. Scan QCitizen ID
    draw_rounded_box(ax, 5, 12.3, 5.0, 0.9, "Scan QCitizen ID", "QR Code / Barcode identifies citizen account", 
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    # 2. Citizen Account Verified
    draw_rounded_box(ax, 5, 10.7, 5.4, 0.9, "Citizen Account Verified", "RPi 5 links account & fetches current balance via Supabase",
                     bg_color=c_gray_bg, edge_color=c_gray_border)

    # 3. Load Bottles
    draw_rounded_box(ax, 5, 9.1, 5.0, 0.9, "Load Bottles", "Resident deposits PET bottles into intake hopper",
                     bg_color=c_gray_bg, edge_color=c_gray_border)

    # Note about removed red box
    ax.text(8.7, 9.1, "Note: Balance updates ONLY\nafter acceptance in Stage 3", 
            ha='left', va='center', fontsize=8.5, color="#C0392B", style='italic',
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FDEDEC", edgecolor="#E74C3C", lw=1))

    # 4. DC Gear Motor
    draw_rounded_box(ax, 5, 7.5, 5.2, 0.9, "DC Gear Motor + Driver (L298N)", "Singulation — releases one bottle at a time",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    # 5. IR Sensor
    draw_rounded_box(ax, 5, 5.9, 5.2, 0.9, "IR / Photoelectric Sensor (E18-D80NK)", "Detects bottle arrival in inspection cradle",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    # Branch Left: Camera -> RPi 5 -> YOLOv8
    draw_rounded_box(ax, 2.5, 4.4, 3.2, 0.8, "Camera Module 3", "Captures high-res bottle frame",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    draw_rounded_box(ax, 2.5, 3.0, 3.4, 0.9, "Raspberry Pi 5 (YOLOv8)", "AI classification: pet size / non-pet",
                     bg_color=c_gray_bg, edge_color=c_gray_border)

    # Branch Right: Load Cell -> ESP32
    draw_rounded_box(ax, 7.5, 4.4, 3.4, 0.8, "Load Cell (HX711)", "Measures empty bottle weight (g)",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    draw_rounded_box(ax, 7.5, 3.0, 3.4, 0.9, "ESP32 Sub-Controller", "Reads HX711 ADC & sends weight to RPi",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    # Convergence: Raspberry Pi 5 Central Decision
    draw_rounded_box(ax, 5, 1.2, 6.2, 1.1, "Raspberry Pi 5 (Central Controller)", "Synthesizes AI Category + Weight for Anti-Fraud Decision",
                     bg_color=c_green_bg, edge_color=c_green_border, title_color="#145A32", sub_color="#196F3D")

    # Arrows
    draw_arrow(ax, (5, 11.85), (5, 11.15))
    draw_arrow(ax, (5, 10.25), (5, 9.55))
    draw_arrow(ax, (5, 8.65), (5, 7.95))
    draw_arrow(ax, (5, 7.05), (5, 6.35))

    # Split arrows from IR
    draw_arrow(ax, (3.5, 5.5), (2.5, 4.8), connectionstyle="arc3,rad=-0.1")
    draw_arrow(ax, (6.5, 5.5), (7.5, 4.8), connectionstyle="arc3,rad=0.1")

    # Left branch down
    draw_arrow(ax, (2.5, 4.0), (2.5, 3.45))
    draw_arrow(ax, (2.5, 2.55), (3.8, 1.75), connectionstyle="arc3,rad=-0.15", label="Category Data", label_pos=(-0.2, 0.2))

    # Right branch down
    draw_arrow(ax, (7.5, 4.0), (7.5, 3.45))
    draw_arrow(ax, (7.5, 2.55), (6.2, 1.75), connectionstyle="arc3,rad=0.15", label="Weight via UART", label_pos=(0.3, 0.2))

    plt.tight_layout()
    plt.savefig("diagrams/diagram_4_intake_corrected.png", dpi=300, bbox_inches='tight')
    plt.close()

# ==============================================================================
# 2. CORRECTED DIAGRAM 3: SORTING & VALUATION (STAGE 2)
# ==============================================================================
def generate_diagram_3():
    fig, ax = plt.subplots(figsize=(11, 14), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 14)
    ax.axis('off')

    c_blue_bg = "#D4E6F1"
    c_blue_border = "#2980B9"
    c_gray_bg = "#EAEDED"
    c_gray_border = "#5D6D7E"
    c_green_bg = "#D5F5E3"
    c_green_border = "#27AE60"
    c_red_bg = "#FADBD8"
    c_red_border = "#E74C3C"

    # Title
    ax.text(5.5, 13.5, "Stage 2: Validation, Actuation & Incentive Valuation", 
            ha='center', va='center', fontsize=14, fontweight='bold', color="#1B4F72")

    # Node 1: Input from Stage 1
    draw_rounded_box(ax, 5.5, 12.3, 6.0, 0.9, "Raspberry Pi 5 (Decision Engine)", "Synthesized category (YOLOv8) + weight (HX711)",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    # Node 2: Decision Box (Accept / Reject)
    draw_rounded_box(ax, 5.5, 10.3, 6.2, 1.2, "Anti-Fraud & Category Validation", 
                     "Is valid PET? (Conf ≥ 85%)\nWeight matches empty bottle tolerance?",
                     bg_color=c_gray_bg, edge_color=c_gray_border)

    # Branch Left: ACCEPT
    draw_rounded_box(ax, 2.8, 8.1, 4.2, 0.9, "MG996R Servo Gate — ACCEPT", "Rotates to 135° — opens path to bin",
                     bg_color=c_green_bg, edge_color=c_green_border)

    draw_rounded_box(ax, 2.8, 6.4, 4.2, 0.9, "PET Storage Compartment", "Bottle safely collected in 60L internal bin",
                     bg_color=c_green_bg, edge_color=c_green_border)

    draw_rounded_box(ax, 2.8, 4.6, 4.4, 0.9, "Fixed Value Table (on RPi 5)", "Lookup credit: Small (₱0.50), Med (₱1.00), Lrg (₱1.50)",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    draw_rounded_box(ax, 2.8, 2.8, 4.4, 0.9, "Credit Citizen Account", "Update balance in Supabase & local SQLite",
                     bg_color=c_green_bg, edge_color=c_green_border)

    # Branch Right: REJECT
    draw_rounded_box(ax, 8.2, 8.1, 4.2, 0.9, "MG996R Servo Gate — REJECT", "Rotates to 45° — diverts to return chute",
                     bg_color=c_red_bg, edge_color=c_red_border)

    draw_rounded_box(ax, 8.2, 6.4, 4.2, 0.9, "Reject / Return Tray", "Container returned to resident",
                     bg_color=c_red_bg, edge_color=c_red_border)

    draw_rounded_box(ax, 8.2, 4.6, 4.2, 0.9, "No Points Credited (₱0.00)", "Kiosk displays rejection reason to resident",
                     bg_color=c_gray_bg, edge_color=c_gray_border)

    # Arrows
    draw_arrow(ax, (5.5, 11.85), (5.5, 10.9))

    # Accept arrow
    draw_arrow(ax, (4.0, 9.7), (2.8, 8.55), connectionstyle="arc3,rad=-0.15", 
               label="YES (Valid PET & Empty)", label_pos=(-0.4, 0.3), label_color="#27AE60")
    draw_arrow(ax, (2.8, 7.65), (2.8, 6.85))
    draw_arrow(ax, (2.8, 5.95), (2.8, 5.05))
    draw_arrow(ax, (2.8, 4.15), (2.8, 3.25))

    # Reject arrow
    draw_arrow(ax, (7.0, 9.7), (8.2, 8.55), connectionstyle="arc3,rad=0.15", 
               label="NO (Non-PET / Liquid Fraud)", label_pos=(0.4, 0.3), label_color="#C0392B")
    draw_arrow(ax, (8.2, 7.65), (8.2, 6.85))
    draw_arrow(ax, (8.2, 5.95), (8.2, 5.05))

    # Convergence arrow to Stage 3 / 4
    draw_rounded_box(ax, 5.5, 1.1, 6.0, 0.9, "Proceed to Stage 3: Output & Cloud Telemetry", "Receipt printing, touchscreen update, & cloud sync",
                     bg_color=c_blue_bg, edge_color=c_blue_border)
    draw_arrow(ax, (2.8, 2.35), (4.5, 1.55), connectionstyle="arc3,rad=-0.1")
    draw_arrow(ax, (8.2, 4.15), (6.5, 1.55), connectionstyle="arc3,rad=0.15")

    plt.tight_layout()
    plt.savefig("diagrams/diagram_3_sorting_corrected.png", dpi=300, bbox_inches='tight')
    plt.close()

# ==============================================================================
# 3. CORRECTED DIAGRAM 2: ARCHITECTURE & OUTPUT / MONITORING
# ==============================================================================
def generate_diagram_2():
    fig, ax = plt.subplots(figsize=(12, 13), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 13)
    ax.axis('off')

    c_blue_bg = "#D4E6F1"
    c_blue_border = "#2980B9"
    c_gray_bg = "#EAEDED"
    c_gray_border = "#5D6D7E"
    c_green_bg = "#D5F5E3"
    c_green_border = "#27AE60"
    c_yellow_bg = "#FCF3CF"
    c_yellow_border = "#F1C40F"

    # Title
    ax.text(6, 12.4, "Stage 3 & Telemetry: Output Distribution & Cloud Monitoring", 
            ha='center', va='center', fontsize=14, fontweight='bold', color="#1B4F72")

    # Left Column: Storage Bin Monitoring
    ax.text(2.5, 11.4, "Storage Bin Level Telemetry", ha='center', va='center', fontsize=11, fontweight='bold', color="#7D6608")
    
    draw_rounded_box(ax, 2.5, 10.3, 3.6, 0.9, "Ultrasonic Sensor (JSN-SR04T)", "Monitors storage bin fill depth",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    draw_rounded_box(ax, 2.5, 8.6, 3.6, 0.9, "ESP32 Sub-Controller", "Reads echo & transmits distance to RPi",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    draw_rounded_box(ax, 2.5, 6.9, 3.8, 0.9, "Raspberry Pi 5 (Gateway)", "Computes bin fill % & evaluates threshold",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    draw_rounded_box(ax, 2.5, 5.0, 3.8, 1.1, "Storage Threshold Reached (≥85%)", "Triggers automated Semaphore SMS\n& updates dashboard status",
                     bg_color=c_yellow_bg, edge_color=c_yellow_border)

    # Right Section: Transaction Finalization
    ax.text(8.2, 11.4, "Transaction Finalization & Output", ha='center', va='center', fontsize=11, fontweight='bold', color="#1B4F72")

    draw_rounded_box(ax, 8.2, 10.3, 4.8, 0.9, "Raspberry Pi 5 (Central Controller)", "Finalizes transaction & signs ledger record",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    # Three outputs from RPi 5
    draw_rounded_box(ax, 5.7, 8.4, 3.0, 1.0, "Kiosk Touchscreen (7\")", "Displays bottle type, amount,\nbalance & storage status",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    draw_rounded_box(ax, 8.2, 8.4, 2.4, 1.0, "Thermal Receipt", "CSN-A2 prints paper\nvoucher with QR code",
                     bg_color=c_blue_bg, edge_color=c_blue_border)

    draw_rounded_box(ax, 10.5, 8.4, 2.6, 1.0, "Supabase Cloud DB", "PostgreSQL database\nstores all ledgers",
                     bg_color=c_green_bg, edge_color=c_green_border)

    # Dashboards below Supabase
    draw_rounded_box(ax, 9.5, 5.7, 3.4, 1.0, "Citizen Dashboard", "Mobile/Web view of personal\nbalance & recycling history",
                     bg_color=c_green_bg, edge_color=c_green_border)

    draw_rounded_box(ax, 6.0, 3.5, 4.6, 1.1, "Barangay Admin Dashboard", "Live monitoring, collection logs,\nfill levels, & alert status",
                     bg_color=c_green_bg, edge_color=c_green_border)

    # Telemetry Arrows (Left column)
    draw_arrow(ax, (2.5, 9.85), (2.5, 9.05))
    draw_arrow(ax, (2.5, 8.15), (2.5, 7.35))
    draw_arrow(ax, (2.5, 6.45), (2.5, 5.55))

    # Alert link to Barangay Dashboard
    draw_arrow(ax, (3.5, 4.45), (4.8, 3.7), linestyle='--', label="Alert Telemetry", label_pos=(0, 0.2))

    # Transaction Arrows (Right side)
    draw_arrow(ax, (7.0, 9.85), (6.2, 8.9), connectionstyle="arc3,rad=0.1")
    draw_arrow(ax, (8.2, 9.85), (8.2, 8.9))
    draw_arrow(ax, (9.4, 9.85), (10.2, 8.9), connectionstyle="arc3,rad=-0.1")

    # Cloud DB to Dashboards
    draw_arrow(ax, (10.2, 7.9), (9.8, 6.2))
    draw_arrow(ax, (10.0, 7.9), (7.5, 4.1), connectionstyle="arc3,rad=0.2")

    # Bottom Callout / Role note
    note_box = FancyBboxPatch((1.5, 0.8), 9.0, 1.2, boxstyle="round,pad=0.2", facecolor="#F8F9F9", edgecolor="#BDC3C7", lw=1.5)
    ax.add_patch(note_box)
    ax.text(6.0, 1.6, "System Reliability & Offline Architecture Note:", ha='center', va='center', fontsize=10, fontweight='bold', color="#2C3E50")
    ax.text(6.0, 1.1, "Cloud connection is not required for physical kiosk operation. If internet drops,\ntransactions cache in local SQLite on RPi 5 and sync to Supabase once reconnected.", 
            ha='center', va='center', fontsize=9, color="#566573")

    plt.tight_layout()
    plt.savefig("diagrams/diagram_2_architecture_corrected.png", dpi=300, bbox_inches='tight')
    plt.close()

# ==============================================================================
# 4. CORRECTED DIAGRAM 1: STORAGE THRESHOLD & COLLECTION LOOP
# ==============================================================================
def generate_diagram_1():
    fig, ax = plt.subplots(figsize=(10, 13), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 13)
    ax.axis('off')

    c_yellow_bg = "#FCF3CF"
    c_yellow_border = "#F1C40F"
    c_gray_bg = "#EAEDED"
    c_gray_border = "#5D6D7E"
    c_orange_bg = "#FAD7A0"
    c_orange_border = "#E67E22"
    c_purple_bg = "#E8DAEF"
    c_purple_border = "#8E44AD"
    c_green_bg = "#D5F5E3"
    c_green_border = "#27AE60"

    # Title
    ax.text(5, 12.3, "Maintenance Cycle: Storage Capacity Alert & Servicing Loop", 
            ha='center', va='center', fontsize=14, fontweight='bold', color="#7D6608")

    # Node 1: Threshold Reached
    draw_rounded_box(ax, 5, 11.0, 5.6, 0.9, "Storage Threshold Reached (≥85%)", "Detected via ultrasonic sensor + ESP32 + RPi 5",
                     bg_color=c_yellow_bg, edge_color=c_yellow_border)

    # Node 2: Automated Dispatch
    draw_rounded_box(ax, 5, 9.2, 5.6, 1.0, "Automated Notification Dispatched", "Dual alert: Barangay Web Dashboard +\nCellular SMS via Semaphore API",
                     bg_color=c_gray_bg, edge_color=c_gray_border)

    # Node 3: Collector Alerted
    draw_rounded_box(ax, 5, 7.3, 5.6, 0.9, "Barangay Culiat Personnel", "Authorized collection team receives instant alert",
                     bg_color=c_orange_bg, edge_color=c_orange_border)

    # Service Area Tag (Purple)
    draw_rounded_box(ax, 8.7, 7.3, 2.2, 0.8, "Service Area", "MATA Compound, Brgy. Culiat",
                     bg_color=c_purple_bg, edge_color=c_purple_border, title_color="#5B2C6F", sub_color="#5B2C6F",
                     title_fontsize=9.5, sub_fontsize=8)

    # Node 4: Collection Action
    draw_rounded_box(ax, 5, 5.4, 5.6, 0.9, "Collects PET Bottles", "Empties the 60L internal storage compartment",
                     bg_color=c_orange_bg, edge_color=c_orange_border)

    # Node 5: Operational Reset (Closed Loop)
    draw_rounded_box(ax, 5, 3.5, 5.6, 0.9, "Storage Capacity Cleared", "Ultrasonic sensor detects empty bin clearance",
                     bg_color=c_green_bg, edge_color=c_green_border, title_color="#145A32", sub_color="#196F3D")

    draw_rounded_box(ax, 5, 1.8, 5.6, 0.9, "Machine Status: Ready", "Alert badge cleared on dashboard & kiosk accepts bottles",
                     bg_color=c_green_bg, edge_color=c_green_border, title_color="#145A32", sub_color="#196F3D")

    # Arrows Downward
    draw_arrow(ax, (5, 10.55), (5, 9.7))
    draw_arrow(ax, (5, 8.7), (5, 7.75))
    draw_arrow(ax, (5, 6.85), (5, 5.85))
    draw_arrow(ax, (5, 4.95), (5, 3.95))
    draw_arrow(ax, (5, 3.05), (5, 2.25))

    # Service area dotted arrow
    draw_arrow(ax, (7.8, 7.3), (7.6, 7.3), linestyle=':', color="#8E44AD")

    # Closed-loop reset arrow back to top!
    draw_arrow(ax, (2.2, 1.8), (2.2, 11.0), connectionstyle="arc3,rad=-0.4", 
               color="#27AE60", lw=2.5, linestyle='--', label="Continuous Monitoring Cycle", label_pos=(-0.7, 0))

    plt.tight_layout()
    plt.savefig("diagrams/diagram_1_storage_loop_corrected.png", dpi=300, bbox_inches='tight')
    plt.close()

# ==============================================================================
# 5. MASTER COMPLETE HARDWARE & SYSTEM BLOCK DIAGRAM
# ==============================================================================
def generate_master_block_diagram():
    fig, ax = plt.subplots(figsize=(16, 11), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 11)
    ax.axis('off')

    c_rpi_bg = "#E8F8F5"
    c_rpi_border = "#117864"
    c_esp_bg = "#EBF5FB"
    c_esp_border = "#2471A3"
    c_sensor_bg = "#FEF9E7"
    c_sensor_border = "#D4AC0D"
    c_actuator_bg = "#FDEDEC"
    c_actuator_border = "#C0392B"
    c_hmi_bg = "#F4ECF7"
    c_hmi_border = "#7D3C98"
    c_cloud_bg = "#EAFAF1"
    c_cloud_border = "#229954"

    # Title
    ax.text(8, 10.4, "JunkVend: Master Hardware & Functional Block Diagram", 
            ha='center', va='center', fontsize=16, fontweight='bold', color="#0E6251")
    ax.text(8, 10.0, "Dual-Controller Architecture: Raspberry Pi 5 (Edge Brain) + ESP32 (Hardware Sub-Controller)", 
            ha='center', va='center', fontsize=11, style='italic', color="#566573")

    # 1. CENTRAL RPI 5 BLOCK
    draw_rounded_box(ax, 8.0, 7.2, 5.2, 3.2, "Raspberry Pi 5 (4GB)\nCentral Edge Microcomputer", 
                     "• Broadcom BCM2712 Quad-Core @ 2.4 GHz\n• Ultralytics YOLOv8 ONNX AI Inference\n• Core Transaction State Machine & Ledger\n• Supabase Cloud Sync & Local SQLite Cache\n• Semaphore SMS API Dispatcher",
                     bg_color=c_rpi_bg, edge_color=c_rpi_border, title_fontsize=11.5, sub_fontsize=9,
                     boxstyle="round,pad=0.25,rounding_size=0.15")

    # 2. ESP32 SUB-CONTROLLER BLOCK
    draw_rounded_box(ax, 8.0, 2.8, 5.2, 2.6, "ESP32 NodeMCU\nHardware Sub-Controller", 
                     "• Xtensa Dual-Core 32-bit LX6 @ 240 MHz\n• Real-Time Interrupt & Sensor Polling\n• HX711 24-bit Load Cell Reader\n• PWM Servo Motor (MG996R) Angle Control\n• DC Singulation Motor Speed (PWM)",
                     bg_color=c_esp_bg, edge_color=c_esp_border, title_fontsize=11.5, sub_fontsize=9,
                     boxstyle="round,pad=0.25,rounding_size=0.15")

    # UART Link between RPi 5 and ESP32
    draw_arrow(ax, (7.2, 5.6), (7.2, 4.1), color="#D35400", lw=3, label="UART 115200 (Telemetry)", label_pos=(-1.1, 0))
    draw_arrow(ax, (8.8, 4.1), (8.8, 5.6), color="#2980B9", lw=3, label="UART 115200 (Commands)", label_pos=(1.1, 0))

    # 3. SENSORS SUBSYSTEM (Left side)
    ax.text(2.5, 9.4, "Sensing & Input Subsystem", ha='center', va='center', fontsize=11, fontweight='bold', color="#7D6608")
    
    # Camera directly to RPi 5
    draw_rounded_box(ax, 2.5, 8.4, 3.6, 1.0, "RPi Camera Module 3", "Sony IMX708 PDAF Autofocus\nConnected via CSI Ribbon",
                     bg_color=c_sensor_bg, edge_color=c_sensor_border)
    draw_arrow(ax, (4.3, 8.4), (5.4, 8.0), color="#117864", lw=2, label="CSI Bus", label_pos=(-0.2, 0.2))

    # QR Scanner directly to RPi 5
    draw_rounded_box(ax, 2.5, 6.8, 3.6, 1.0, "GM65 Barcode / QR Scanner", "CMOS Module for QCitizen ID\nConnected via USB HID",
                     bg_color=c_sensor_bg, edge_color=c_sensor_border)
    draw_arrow(ax, (4.3, 6.8), (5.4, 7.0), color="#117864", lw=2, label="USB HID", label_pos=(-0.2, 0.2))

    # Sensors wired to ESP32
    draw_rounded_box(ax, 2.5, 4.8, 3.6, 1.0, "E18-D80NK IR Sensor", "Detects bottle in cradle\nActive LOW GPIO 14",
                     bg_color=c_sensor_bg, edge_color=c_sensor_border)
    draw_arrow(ax, (4.3, 4.8), (5.4, 3.8), color="#2471A3", lw=2, label="Digital GPIO", label_pos=(-0.2, 0.2))

    draw_rounded_box(ax, 2.5, 3.2, 3.6, 1.0, "Load Cell (5kg) + HX711", "Anti-fraud weight verification\n2-wire DOUT/CLK to GPIO 4,5",
                     bg_color=c_sensor_bg, edge_color=c_sensor_border)
    draw_arrow(ax, (4.3, 3.2), (5.4, 2.9), color="#2471A3", lw=2, label="2-Wire Bus", label_pos=(-0.2, 0.2))

    draw_rounded_box(ax, 2.5, 1.6, 3.6, 1.0, "JSN-SR04T Ultrasonic Sensor", "Waterproof bin fill depth\nTrig/Echo GPIO 25,26 (Level Shifted)",
                     bg_color=c_sensor_bg, edge_color=c_sensor_border)
    draw_arrow(ax, (4.3, 1.6), (5.4, 2.1), color="#2471A3", lw=2, label="Trig / Echo", label_pos=(-0.2, 0.2))

    # 4. ACTUATION & POWER SUBSYSTEM (Bottom right)
    ax.text(13.5, 4.4, "Mechanical Actuators", ha='center', va='center', fontsize=11, fontweight='bold', color="#78281F")

    draw_rounded_box(ax, 13.5, 3.2, 3.6, 1.0, "L298N + 12V DC Gear Motor", "Bottle singulation & hopper intake\nDual H-Bridge Motor Driver",
                     bg_color=c_actuator_bg, edge_color=c_actuator_border)
    draw_arrow(ax, (10.6, 2.8), (11.7, 3.2), color="#C0392B", lw=2, label="PWM / Dir", label_pos=(0, 0.2))

    draw_rounded_box(ax, 13.5, 1.6, 3.6, 1.0, "MG996R Metal Gear Servo", "Two-way sorting chute\n45° Reject / 135° Accept",
                     bg_color=c_actuator_bg, edge_color=c_actuator_border)
    draw_arrow(ax, (10.6, 2.0), (11.7, 1.6), color="#C0392B", lw=2, label="50Hz PWM", label_pos=(0, 0.2))

    # 5. HMI & OUTPUT SUBSYSTEM (Top right)
    ax.text(13.5, 9.4, "Kiosk HMI & Cloud Ecosystem", ha='center', va='center', fontsize=11, fontweight='bold', color="#4A235A")

    draw_rounded_box(ax, 13.5, 8.4, 3.6, 1.0, "7\" Touchscreen Display", "Interactive Kiosk Web UI\nMicro-HDMI + USB Touch",
                     bg_color=c_hmi_bg, edge_color=c_hmi_border)
    draw_arrow(ax, (10.6, 8.0), (11.7, 8.4), color="#7D3C98", lw=2, label="HDMI/USB", label_pos=(0, 0.2))

    draw_rounded_box(ax, 13.5, 6.8, 3.6, 1.0, "CSN-A2 Thermal Printer", "58mm receipt paper vouchers\nESC/POS over USB/Serial",
                     bg_color=c_hmi_bg, edge_color=c_hmi_border)
    draw_arrow(ax, (10.6, 7.0), (11.7, 6.8), color="#7D3C98", lw=2, label="USB/TTL", label_pos=(0, 0.2))

    draw_rounded_box(ax, 13.5, 5.2, 3.6, 1.0, "Supabase & Semaphore Cloud", "PostgreSQL DB + SMS Gateway\nCitizen & Admin Dashboards",
                     bg_color=c_cloud_bg, edge_color=c_cloud_border)
    draw_arrow(ax, (10.6, 6.0), (11.7, 5.2), color="#229954", lw=2, label="Wi-Fi / 4G", label_pos=(0, 0.2))

    plt.tight_layout()
    plt.savefig("diagrams/master_system_block_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()

if __name__ == "__main__":
    print("Generating corrected diagrams...")
    generate_diagram_4()
    print("[OK] Diagram 4 (Intake) generated.")
    generate_diagram_3()
    print("[OK] Diagram 3 (Sorting) generated.")
    generate_diagram_2()
    print("[OK] Diagram 2 (Architecture & Output) generated.")
    generate_diagram_1()
    print("[OK] Diagram 1 (Maintenance Loop) generated.")
    generate_master_block_diagram()
    print("[OK] Master System Block Diagram generated.")
    print("All diagrams saved to ./diagrams/ directory!")
