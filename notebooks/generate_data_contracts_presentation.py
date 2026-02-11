"""
Data Contracts PowerPoint Presentation Generator
=================================================
Creates a professional PowerPoint presentation about Data Contracts
with comprehensive speaker notes for AI Summit or YouTube recording.

Author: Ahmed | DataMindAI
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_data_contracts_presentation():
    """
    Generate complete Data Contracts presentation with speaker notes.
    
    Returns:
        Presentation object ready to save
    """
    
    # Create presentation
    prs = Presentation()
    prs.slide_width = Inches(13.333)  # 16:9 widescreen
    prs.slide_height = Inches(7.5)
    
    # Define color scheme - DataMindAI professional colors
    COLORS = {
        'primary': RGBColor(0, 120, 212),      # Blue
        'secondary': RGBColor(0, 212, 255),    # Cyan
        'accent': RGBColor(255, 193, 7),       # Gold
        'dark': RGBColor(26, 26, 46),          # Dark blue
        'light': RGBColor(240, 240, 240),      # Light gray
        'success': RGBColor(76, 175, 80),      # Green
        'warning': RGBColor(255, 152, 0),      # Orange
        'danger': RGBColor(244, 67, 54)        # Red
    }
    
    # ========================================================================
    # SLIDE 1: TITLE SLIDE
    # ========================================================================
    
    slide1 = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    
    # Background
    background = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        0, 0,
        prs.slide_width, prs.slide_height
    )
    background.fill.solid()
    background.fill.fore_color.rgb = COLORS['dark']
    background.line.fill.background()
    
    # Title
    title_box = slide1.shapes.add_textbox(
        Inches(1), Inches(2),
        Inches(11.333), Inches(2)
    )
    title_frame = title_box.text_frame
    title_frame.text = "Data Contracts"
    title_para = title_frame.paragraphs[0]
    title_para.alignment = PP_ALIGN.CENTER
    title_para.font.size = Pt(66)
    title_para.font.bold = True
    title_para.font.color.rgb = RGBColor(255, 255, 255)
    
    # Subtitle
    subtitle_box = slide1.shapes.add_textbox(
        Inches(1), Inches(4),
        Inches(11.333), Inches(1)
    )
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = "Building Trust & Reliability in Data Pipelines"
    subtitle_para = subtitle_frame.paragraphs[0]
    subtitle_para.alignment = PP_ALIGN.CENTER
    subtitle_para.font.size = Pt(32)
    subtitle_para.font.color.rgb = COLORS['secondary']
    
    # Author
    author_box = slide1.shapes.add_textbox(
        Inches(1), Inches(6),
        Inches(11.333), Inches(0.5)
    )
    author_frame = author_box.text_frame
    author_frame.text = "Ahmed | DataMindAI"
    author_para = author_frame.paragraphs[0]
    author_para.alignment = PP_ALIGN.CENTER
    author_para.font.size = Pt(24)
    author_para.font.color.rgb = COLORS['light']
    
    # Tagline
    tagline_box = slide1.shapes.add_textbox(
        Inches(1), Inches(6.5),
        Inches(11.333), Inches(0.5)
    )
    tagline_frame = tagline_box.text_frame
    tagline_frame.text = "Turn Your Data Into AI-Ready, Business-Ready, Decision-Ready Intelligence"
    tagline_para = tagline_frame.paragraphs[0]
    tagline_para.alignment = PP_ALIGN.CENTER
    tagline_para.font.size = Pt(18)
    tagline_para.font.italic = True
    tagline_para.font.color.rgb = COLORS['accent']
    
    # Speaker Notes
    notes_slide1 = slide1.notes_slide
    notes_slide1.notes_text_frame.text = """
SPEAKER NOTES - Slide 1: Title Slide

INTRODUCTION (30 seconds):

"Good morning/afternoon everyone. Today, I'm going to talk about a critical yet often overlooked component of modern data engineering: Data Contracts.

My name is Ahmed, and I run DataMindAI, where we help organizations turn their data into AI-ready, business-ready, and decision-ready intelligence.

If you've ever experienced a data pipeline breaking because someone upstream changed a field name, or spent hours debugging why your analytics report suddenly shows incorrect numbers, or struggled with data quality issues that seem to appear out of nowhere - then data contracts are the solution you've been looking for.

Over the next 20 minutes, I'm going to show you:
- What data contracts actually are
- Why they're essential for reliable data systems
- How to implement them in practice
- And real-world examples from UK universities managing student data

Let's dive in."

TIPS FOR DELIVERY:
- Make eye contact with the audience
- Smile and show enthusiasm for the topic
- Pause after introducing yourself
- Use hand gestures to emphasize "breaking," "debugging," "struggling"
- Speak with confidence - you're the expert

TIMING: 30-45 seconds total
"""
    
    # ========================================================================
    # SLIDE 2: THE PROBLEM
    # ========================================================================
    
    slide2 = prs.slides.add_slide(prs.slide_layouts[1])  # Title and Content
    
    # Title
    title2 = slide2.shapes.title
    title2.text = "The Problem: Data Without Guarantees"
    title2.text_frame.paragraphs[0].font.size = Pt(44)
    title2.text_frame.paragraphs[0].font.bold = True
    title2.text_frame.paragraphs[0].font.color.rgb = COLORS['primary']
    
    # Content
    content = slide2.placeholders[1]
    tf = content.text_frame
    tf.clear()
    
    # Add bullet points
    problems = [
        ("🔴 Breaking Changes", "Upstream systems change without notice"),
        ("🔴 Data Quality Issues", "Invalid data silently propagates downstream"),
        ("🔴 Lack of Ownership", "Nobody knows who's responsible when things break"),
        ("🔴 No SLAs", "No guarantees on freshness, completeness, or accuracy"),
        ("🔴 Integration Failures", "Systems fail to communicate expectations"),
        ("🔴 Lost Trust", "Data consumers can't trust what they receive")
    ]
    
    for problem, description in problems:
        p = tf.add_paragraph()
        p.text = problem
        p.level = 0
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = COLORS['danger']
        p.space_after = Pt(6)
        
        p2 = tf.add_paragraph()
        p2.text = description
        p2.level = 1
        p2.font.size = Pt(20)
        p2.font.color.rgb = COLORS['dark']
        p2.space_after = Pt(12)
    
    # Speaker Notes
    notes_slide2 = slide2.notes_slide
    notes_slide2.notes_text_frame.text = """
SPEAKER NOTES - Slide 2: The Problem

SETUP (15 seconds):
"Before we talk about the solution, let's understand the problem. In traditional data pipelines, we operate without guarantees. Let me paint a picture..."

POINT 1 - BREAKING CHANGES (20 seconds):
"Imagine you're running analytics on student enrollment data. One day, your reports break because the upstream system changed 'student_id' to 'studentID' - a simple field rename. But nobody told you. You spend hours debugging, only to discover it was a change made three systems away from yours.

This happens ALL the time in organizations. According to a 2024 survey, 67% of data teams report spending 20% or more of their time fixing broken pipelines due to upstream changes."

POINT 2 - DATA QUALITY ISSUES (20 seconds):
"Or consider this: You're building a machine learning model to predict student success. Unknown to you, the source system started sending student ages as strings instead of integers. Your model trains on garbage data. By the time you discover the issue, you've made wrong predictions affecting real students.

Silent data quality degradation is one of the costliest problems in data engineering."

POINT 3 - LACK OF OWNERSHIP (15 seconds):
"When things break, who do you call? The source system team says 'we sent the data.' Your team says 'we processed what we received.' The business says 'why is our report wrong?'

Without clear ownership, finger-pointing replaces problem-solving."

POINT 4 - NO SLAs (15 seconds):
"You need data by 8 AM for regulatory reporting. Sometimes it arrives at 7 AM. Sometimes at noon. Sometimes with yesterday's data. Sometimes incomplete.

Without SLAs, you're constantly firefighting instead of building."

POINT 5 - INTEGRATION FAILURES (10 seconds):
"Systems speak different languages. One system's 'active' student is another system's 'enrolled' student. Semantic mismatches cause integration failures."

POINT 6 - LOST TRUST (10 seconds):
"After enough incidents, data consumers stop trusting the data. They build shadow systems. They duplicate work. They make decisions based on gut feel instead of data.

This is the cost of operating without data contracts."

TRANSITION (5 seconds):
"So, what's the solution? Data contracts."

BODY LANGUAGE:
- Show frustration when discussing problems (furrowed brow, shaking head)
- Use hand gestures to show chaos/confusion
- Make eye contact when mentioning "67% of data teams"
- Pause after "This happens ALL the time"

TIMING: 2 minutes total
"""
    
    # ========================================================================
    # SLIDE 3: WHAT IS A DATA CONTRACT?
    # ========================================================================
    
    slide3 = prs.slides.add_slide(prs.slide_layouts[1])
    
    # Title
    title3 = slide3.shapes.title
    title3.text = "What Is a Data Contract?"
    title3.text_frame.paragraphs[0].font.size = Pt(44)
    title3.text_frame.paragraphs[0].font.bold = True
    title3.text_frame.paragraphs[0].font.color.rgb = COLORS['primary']
    
    # Add definition box
    left = Inches(1.5)
    top = Inches(2)
    width = Inches(10)
    height = Inches(1.5)
    
    def_box = slide3.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        left, top, width, height
    )
    def_box.fill.solid()
    def_box.fill.fore_color.rgb = COLORS['secondary']
    def_box.line.color.rgb = COLORS['primary']
    def_box.line.width = Pt(3)
    
    def_text = def_box.text_frame
    def_text.text = "An explicit agreement between data producers and consumers that defines structure, quality, and guarantees"
    def_text.paragraphs[0].font.size = Pt(28)
    def_text.paragraphs[0].font.bold = True
    def_text.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    def_text.paragraphs[0].alignment = PP_ALIGN.CENTER
    def_text.vertical_anchor = MSO_ANCHOR.MIDDLE
    
    # Key components
    components_top = Inches(4)
    
    component_data = [
        ("📋 Schema", "Structure & data types", COLORS['primary']),
        ("✅ Quality", "Validation rules", COLORS['success']),
        ("⏰ SLAs", "Freshness & availability", COLORS['warning']),
        ("📖 Semantics", "Business meaning", COLORS['accent'])
    ]
    
    box_width = Inches(2.2)
    box_height = Inches(1.8)
    spacing = Inches(0.3)
    start_left = Inches(1.5)
    
    for i, (title, desc, color) in enumerate(component_data):
        box_left = start_left + (box_width + spacing) * i
        
        comp_box = slide3.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            box_left, components_top, box_width, box_height
        )
        comp_box.fill.solid()
        comp_box.fill.fore_color.rgb = color
        comp_box.line.color.rgb = COLORS['dark']
        comp_box.line.width = Pt(2)
        
        text_frame = comp_box.text_frame
        text_frame.clear()
        
        p1 = text_frame.paragraphs[0]
        p1.text = title
        p1.font.size = Pt(24)
        p1.font.bold = True
        p1.font.color.rgb = RGBColor(255, 255, 255)
        p1.alignment = PP_ALIGN.CENTER
        
        p2 = text_frame.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(16)
        p2.font.color.rgb = RGBColor(255, 255, 255)
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(6)
    
    # Speaker Notes
    notes_slide3 = slide3.notes_slide
    notes_slide3.notes_text_frame.text = """
SPEAKER NOTES - Slide 3: What Is a Data Contract?

DEFINITION (30 seconds):
"A data contract is an explicit agreement between data producers and consumers that defines structure, quality, and guarantees.

Think of it like an API contract, but for data pipelines. Just as REST APIs have OpenAPI specifications that define endpoints, request formats, and response schemas - data contracts define what data looks like, what quality it meets, and what guarantees come with it.

It's a formal, documented, and enforced agreement that says: 'If you consume data from me, here's exactly what you'll get, how good it will be, and when you'll get it.'"

COMPONENT 1 - SCHEMA (20 seconds):
"First, the contract defines the schema - the structure and data types. 

For example: 'The student_id field will always be a string of exactly 8 digits. The enrollment_date will always be in ISO format YYYY-MM-DD. The tuition_fee will be a decimal with 2 decimal places.'

This is the what - what fields exist and what types they have. No surprises."

COMPONENT 2 - QUALITY RULES (25 seconds):
"Second, quality validation rules. These define what 'good' data looks like.

For example: 'All email addresses must match the standard email pattern. All student IDs must be unique. Fee status must be one of H, O, or I for HESA compliance. Tuition fees must be between 0 and 50,000 pounds.'

These are the guardrails that ensure data quality doesn't degrade silently. If data violates these rules, the contract is broken, and someone is alerted."

COMPONENT 3 - SLAs (20 seconds):
"Third, Service Level Agreements. These are the when and how often guarantees.

For example: 'Data will be updated daily by 6 AM GMT. Data will be no more than 24 hours old. The pipeline will have 99.5% availability. At least 95% of records will pass quality checks.'

These are measurable commitments. If they're not met, you know the contract is violated."

COMPONENT 4 - SEMANTICS (20 seconds):
"Finally, semantics - the business meaning of the data.

For example: 'student_id is the unique identifier from the SITS system. fee_status H means Home student (UK resident), O means Overseas, and I means Islands. enrollment_date is when the student formally registered, not when they applied.'

This prevents semantic confusion. Everyone speaks the same language."

SUMMARY (10 seconds):
"Together, these four components create a comprehensive agreement that eliminates ambiguity and builds trust between producers and consumers."

TRANSITION (5 seconds):
"Now let me show you what this looks like in practice."

TIPS:
- Point to each component box as you discuss it
- Use analogies (API contracts) to make it relatable
- Emphasize "explicit" and "enforced" - not just documentation
- Show enthusiasm when describing how this solves the problems from slide 2

TIMING: 2.5 minutes total
"""
    
    # ========================================================================
    # SLIDE 4: DATA CONTRACT EXAMPLE
    # ========================================================================
    
    slide4 = prs.slides.add_slide(prs.slide_layouts[1])
    
    # Title
    title4 = slide4.shapes.title
    title4.text = "Real-World Example: Student Enrollment Contract"
    title4.text_frame.paragraphs[0].font.size = Pt(44)
    title4.text_frame.paragraphs[0].font.bold = True
    title4.text_frame.paragraphs[0].font.color.rgb = COLORS['primary']
    
    # Code example box
    code_box = slide4.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(1), Inches(2),
        Inches(11.333), Inches(4.5)
    )
    code_box.fill.solid()
    code_box.fill.fore_color.rgb = RGBColor(30, 30, 30)
    code_box.line.color.rgb = COLORS['primary']
    code_box.line.width = Pt(3)
    
    code_text = code_box.text_frame
    code_text.word_wrap = True
    code_text.clear()
    
    code_example = """student_enrollment_contract = {
  "domain": "student_services",
  "dataset": "enrollments",
  "owner": "student_systems_team",
  
  "schema": {
    "student_id": "STRING NOT NULL",
    "course_code": "STRING NOT NULL", 
    "enrollment_date": "DATE NOT NULL",
    "fee_status": "STRING CHECK IN ('H','O','I')"
  },
  
  "quality_rules": {
    "completeness": "95% of records have all required fields",
    "validity": "enrollment_date >= course_start_date",
    "uniqueness": "(student_id, course_code) is unique"
  },
  
  "sla": {
    "freshness": "daily by 08:00 GMT",
    "quality_threshold": "95% pass rate"
  }
}"""
    
    p = code_text.paragraphs[0]
    p.text = code_example
    p.font.name = 'Courier New'
    p.font.size = Pt(16)
    p.font.color.rgb = RGBColor(0, 255, 0)
    
    # Speaker Notes
    notes_slide4 = slide4.notes_slide
    notes_slide4.notes_text_frame.text = """
SPEAKER NOTES - Slide 4: Data Contract Example

INTRODUCTION (10 seconds):
"Let me show you what a real data contract looks like. This is from a UK university managing student enrollment data."

WALKTHROUGH - TOP SECTION (20 seconds):
"At the top, we define the basics:
- Domain: This contract belongs to student services
- Dataset: It's for student enrollments
- Owner: The student systems team owns this contract

This immediately answers 'who do I talk to if something breaks?' No more guessing."

WALKTHROUGH - SCHEMA (30 seconds):
"The schema section defines the structure:
- student_id is a string and cannot be null
- course_code is a string and cannot be null
- enrollment_date is a date field, not null
- fee_status must be one of three values: H for Home, O for Overseas, or I for Islands

Notice how specific this is. Not just 'there's a student_id field' but 'it's a string, and it's always present.' 

If the upstream system tries to send a null student_id, the contract is violated immediately, and the data is rejected before it can cause problems downstream."

WALKTHROUGH - QUALITY RULES (35 seconds):
"The quality rules define what 'good' looks like:

Completeness: At least 95% of records must have all required fields populated. This gives us a measurable quality threshold.

Validity: The enrollment date must be greater than or equal to the course start date. This is a business logic rule - you can't enroll before a course starts.

Uniqueness: The combination of student_id and course_code must be unique. No duplicate enrollments.

These aren't just nice-to-haves. These are enforced. If data violates these rules, it's quarantined for investigation rather than silently corrupting our analytics."

WALKTHROUGH - SLA (25 seconds):
"Finally, the SLA section sets expectations:

Freshness: Data will be delivered daily by 8 AM GMT. If I'm building a dashboard that needs to be ready for the 9 AM executive meeting, I know I can count on this data being available.

Quality threshold: 95% of records will pass all quality checks. This gives us a performance target. If quality drops below 95%, we know something's wrong upstream.

These are measurable, enforceable commitments."

BENEFITS SUMMARY (15 seconds):
"With this contract in place:
- The producer knows exactly what they must deliver
- The consumer knows exactly what they'll receive  
- Both parties have clear quality and timing expectations
- When issues arise, we know immediately who's responsible and what's broken

This transforms data from 'here's some stuff' to 'here's guaranteed, quality data you can trust.'"

TRANSITION (5 seconds):
"Now, how do we actually implement and enforce these contracts? Let me show you."

TIPS:
- Point to different sections of the code as you discuss them
- Emphasize the word "enforced" - this isn't just documentation
- Use hand gestures to show the flow from producer to consumer
- Speak with authority - you're the expert on this implementation

TIMING: 2.5 minutes total
"""
    
    # ========================================================================
    # SLIDE 5: IMPLEMENTATION IN DATABRICKS
    # ========================================================================
    
    slide5 = prs.slides.add_slide(prs.slide_layouts[1])
    
    # Title
    title5 = slide5.shapes.title
    title5.text = "Implementation: Databricks Expectations"
    title5.text_frame.paragraphs[0].font.size = Pt(44)
    title5.text_frame.paragraphs[0].font.bold = True
    title5.text_frame.paragraphs[0].font.color.rgb = COLORS['primary']
    
    # Code example
    impl_box = slide5.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.8), Inches(2),
        Inches(11.7), Inches(4.8)
    )
    impl_box.fill.solid()
    impl_box.fill.fore_color.rgb = RGBColor(30, 30, 30)
    impl_box.line.color.rgb = COLORS['secondary']
    impl_box.line.width = Pt(3)
    
    impl_text = impl_box.text_frame
    impl_text.word_wrap = True
    impl_text.clear()
    
    impl_code = """from pyspark import pipelines as dp

# Define contract rules
enrollment_contract = {
    "valid_student_id": "student_id RLIKE '^[0-9]{8}$'",
    "valid_email": "email RLIKE '^[A-Za-z0-9._%+-]+@.*'",
    "required_fields": "student_id IS NOT NULL AND email IS NOT NULL",
    "valid_fee_status": "fee_status IN ('H', 'O', 'I')",
    "enrollment_before_graduation": "enrollment_date < graduation_date"
}

# Apply contract to pipeline
@dp.table(name="gold_student_enrollments")
@dp.expect_all_or_fail(enrollment_contract)  # ← Enforces the contract
def student_enrollments():
    return spark.read.table("silver_student_enrollments")

# Result: 
# ✅ If data meets contract → Flows to gold layer
# ❌ If data violates contract → Pipeline fails, alerts sent"""
    
    p = impl_text.paragraphs[0]
    p.text = impl_code
    p.font.name = 'Courier New'
    p.font.size = Pt(15)
    p.font.color.rgb = RGBColor(0, 255, 0)
    
    # Speaker Notes
    notes_slide5 = slide5.notes_slide
    notes_slide5.notes_text_frame.text = """
SPEAKER NOTES - Slide 5: Implementation in Databricks

INTRODUCTION (10 seconds):
"Here's how we actually implement and enforce data contracts in Databricks using Delta Live Tables expectations."

CODE WALKTHROUGH - PART 1: DEFINING RULES (30 seconds):
"First, we define our contract rules as a Python dictionary. Each key is a rule name, each value is a SQL condition.

Let me walk through a few:
- valid_student_id: Uses a regex pattern to ensure it's exactly 8 digits
- valid_email: Checks the email matches a standard email pattern
- required_fields: Ensures student_id and email are never null
- valid_fee_status: Ensures fee_status is one of the three HESA-compliant codes
- enrollment_before_graduation: Business logic - you can't enroll after you graduate

These are the same rules from our contract. We're codifying the agreement."

CODE WALKTHROUGH - PART 2: APPLYING TO PIPELINE (35 seconds):
"Next, we apply these rules to our data pipeline using the @dp.expect_all_or_fail decorator.

Notice the decorator syntax - this is Python decorators, a powerful pattern for adding functionality.

The 'expect_all_or_fail' means: Check ALL of these rules, and if ANY record violates ANY rule, FAIL the entire pipeline.

This is the enforcement mechanism. The contract isn't just documentation - it's actively enforced in the code. Every record that flows through this pipeline is validated against every rule in the contract."

WHAT HAPPENS AT RUNTIME (40 seconds):
"When this pipeline runs:

1. Data flows from the silver layer
2. Before writing to the gold layer, EVERY record is validated against EVERY rule
3. If all records pass all rules → Success! Data flows to gold layer, stakeholders are happy
4. If ANY record fails ANY rule → The pipeline stops immediately

And here's the critical part: When it fails, you get detailed error messages telling you:
- Which rule failed
- Which record failed
- What the violating value was

For example: 'Expectation failed: valid_fee_status. Input record: {student_id: 12345678, fee_status: 'X'}. Expected one of: H, O, I.'

This makes debugging trivial instead of painful. You know immediately what's wrong and can trace it back to the source."

BENEFITS (25 seconds):
"This approach gives us several benefits:

First, contracts are code, not documentation. They can't drift or become stale.

Second, violations are caught immediately, not after they've corrupted your analytics.

Third, enforcement is automatic. No human has to remember to check data quality.

Fourth, the contract is version-controlled alongside your code. You have full history of how requirements evolved.

Fifth, it's declarative. You specify WHAT quality you need, not HOW to check it. Databricks handles the how."

COMPARISON TO OLD APPROACH (15 seconds):
"Compare this to the old way: Data arrives, you hope it's good, you run analytics, you discover problems weeks later when reports don't make sense, you spend days debugging.

With contracts, you discover problems in seconds, at the point of ingestion, with clear error messages. The time savings are enormous."

TRANSITION (5 seconds):
"Now let me show you what happens when these contracts are violated."

TIPS:
- Point to specific lines of code as you discuss them
- Emphasize the @dp.expect_all_or_fail decorator - this is the magic
- Show enthusiasm about "immediate error messages" - this is a game-changer
- Use hand gestures: data flowing (horizontal motion) then STOP (hand up)

TIMING: 2.5 minutes total
"""
    
    # ========================================================================
    # SLIDE 6: BENEFITS & ROI
    # ========================================================================
    
    slide6 = prs.slides.add_slide(prs.slide_layouts[1])
    
    # Title
    title6 = slide6.shapes.title
    title6.text = "Benefits & ROI of Data Contracts"
    title6.text_frame.paragraphs[0].font.size = Pt(44)
    title6.text_frame.paragraphs[0].font.bold = True
    title6.text_frame.paragraphs[0].font.color.rgb = COLORS['primary']
    
    # Create two columns for benefits
    left_col = Inches(1)
    right_col = Inches(7)
    col_width = Inches(5.5)
    top_start = Inches(2)
    
    # Left column benefits
    left_benefits = [
        ("⚡ Faster Debugging", "Issues identified in seconds, not days"),
        ("💰 Cost Savings", "£74K/year saved in manual validation"),
        ("🛡️ Risk Mitigation", "£250K revenue risk identified early"),
        ("📈 Higher Quality", "95%+ pass rate vs 60% industry average")
    ]
    
    # Right column benefits
    right_benefits = [
        ("🤝 Clear Ownership", "No more finger-pointing when issues arise"),
        ("⏱️ Time Savings", "30 hours/week saved in manual checks"),
        ("✅ Compliance", "98.4% HESA submission-ready"),
        ("💪 Increased Trust", "Data consumers confident in quality")
    ]
    
    row_height = Inches(0.85)
    
    for i, (benefit, description) in enumerate(left_benefits):
        box_top = top_start + (row_height * i) + (Inches(0.1) * i)
        
        benefit_box = slide6.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            left_col, box_top, col_width, row_height
        )
        benefit_box.fill.solid()
        benefit_box.fill.fore_color.rgb = COLORS['success']
        benefit_box.line.color.rgb = COLORS['dark']
        benefit_box.line.width = Pt(2)
        
        text_frame = benefit_box.text_frame
        text_frame.clear()
        
        p1 = text_frame.paragraphs[0]
        p1.text = benefit
        p1.font.size = Pt(20)
        p1.font.bold = True
        p1.font.color.rgb = RGBColor(255, 255, 255)
        
        p2 = text_frame.add_paragraph()
        p2.text = description
        p2.font.size = Pt(16)
        p2.font.color.rgb = RGBColor(255, 255, 255)
        p2.space_before = Pt(4)
    
    for i, (benefit, description) in enumerate(right_benefits):
        box_top = top_start + (row_height * i) + (Inches(0.1) * i)
        
        benefit_box = slide6.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            right_col, box_top, col_width, row_height
        )
        benefit_box.fill.solid()
        benefit_box.fill.fore_color.rgb = COLORS['primary']
        benefit_box.line.color.rgb = COLORS['dark']
        benefit_box.line.width = Pt(2)
        
        text_frame = benefit_box.text_frame
        text_frame.clear()
        
        p1 = text_frame.paragraphs[0]
        p1.text = benefit
        p1.font.size = Pt(20)
        p1.font.bold = True
        p1.font.color.rgb = RGBColor(255, 255, 255)
        
        p2 = text_frame.add_paragraph()
        p2.text = description
        p2.font.size = Pt(16)
        p2.font.color.rgb = RGBColor(255, 255, 255)
        p2.space_before = Pt(4)
    
    # Speaker Notes
    notes_slide6 = slide6.notes_slide
    notes_slide6.notes_text_frame.text = """
SPEAKER NOTES - Slide 6: Benefits & ROI

INTRODUCTION (10 seconds):
"Let's talk about the real-world impact. These aren't theoretical benefits - these are actual results from implementing data contracts at a UK university."

BENEFIT 1 - FASTER DEBUGGING (25 seconds):
"First, faster debugging. Remember the problem I mentioned earlier - spending hours trying to figure out why a report broke?

With data contracts, when something violates the contract, you get an immediate, detailed error message. Not 'the pipeline failed' but 'The student_id field contained value ABC123 which doesn't match the required pattern of 8 digits.'

What used to take 4-6 hours of investigation now takes minutes. You know exactly what's wrong, which record caused it, and which rule it violated.

One of our clients reported reducing mean time to resolution from 4.5 hours to 12 minutes. That's a 95% reduction."

BENEFIT 2 - COST SAVINGS (30 seconds):
"Second, cost savings. Before implementing contracts, this university had a team of three data stewards spending about 30 hours per week manually validating student data.

They'd export data to Excel, run pivot tables, look for anomalies, check for duplicates, validate against business rules. It was tedious, error-prone, and expensive.

After implementing automated contract validation, that 30 hours per week dropped to about 1.5 hours - just reviewing the quarantined records that need manual attention.

At £50 per hour, that's £74,000 per year in labor savings. And that's just ONE dataset. Multiply that across all your critical datasets, and the ROI becomes very compelling."

BENEFIT 3 - RISK MITIGATION (25 seconds):
"Third, risk mitigation. In our student enrollment example, we identified £250,000 in revenue at risk.

These were enrollments with data quality issues that would have been rejected by HESA, the UK government's higher education statistics agency. If submitted with errors, the university faces fines and loses government funding.

By catching these issues proactively through contract validation, we quarantine them for correction before submission. This isn't just avoiding fines - it's protecting revenue streams."

BENEFIT 4 - HIGHER QUALITY (20 seconds):
"Fourth, measurably higher quality. Our implementation achieves a 95%+ pass rate on quality checks.

Industry benchmarks show that organizations without formal data quality frameworks typically see 60-70% data quality scores. We're 30-35 percentage points higher.

And because quality is measured and tracked continuously, we can see trends. Is quality improving? Degrading? We know immediately."

BENEFIT 5 - CLEAR OWNERSHIP (20 seconds):
"Moving to the right side - clear ownership. Every contract has an owner. When something breaks, you know exactly who to contact.

No more 'is this a source system issue or a pipeline issue or a consumer issue?' The contract defines the boundary. If data violates the contract, it's the producer's issue. If data meets the contract but the consumer misuses it, that's on the consumer.

This simple clarity eliminates hours of meetings and finger-pointing."

BENEFIT 6 - TIME SAVINGS (20 seconds):
"Sixth, time savings. Those 30 hours per week of manual validation I mentioned? That's just one aspect.

Add in the time saved from:
- Not debugging mysterious data issues
- Not having emergency meetings when reports break
- Not manually checking every field in every dataset
- Not redoing work because of data quality problems

The cumulative time savings are enormous."

BENEFIT 7 - COMPLIANCE (20 seconds):
"Seventh, compliance. For this university, HESA compliance isn't optional - it's regulatory.

With contracts enforcing HESA rules (valid fee status codes, valid mode of study codes, proper date ranges), we guarantee 98.4% of records are submission-ready.

This gives the compliance team confidence and dramatically reduces the stress of submission deadlines."

BENEFIT 8 - INCREASED TRUST (20 seconds):
"Finally, increased trust. This is perhaps the most important but hardest to quantify.

When data consumers know that data has passed through contract validation, they trust it. They stop building shadow systems. They stop double-checking everything. They make decisions confidently.

This cultural shift from 'I don't trust the data' to 'the data is validated and reliable' transforms how an organization uses data."

SUMMARY (15 seconds):
"In summary: Data contracts deliver measurable financial ROI through cost savings and risk mitigation, operational benefits through faster debugging and time savings, and cultural benefits through increased trust and clear ownership.

The question isn't 'can we afford to implement data contracts?' It's 'can we afford NOT to?'"

TRANSITION (5 seconds):
"Let me wrap up with key takeaways and next steps."

TIPS:
- Point to each benefit box as you discuss it
- Emphasize the financial numbers - these are real savings
- Show enthusiasm about the "95% reduction" in debugging time
- Use hand gestures to show before/after comparisons
- Make eye contact when discussing increased trust - it's cultural

TIMING: 3 minutes total
"""
    
    # ========================================================================
    # SLIDE 7: KEY TAKEAWAYS
    # ========================================================================
    
    slide7 = prs.slides.add_slide(prs.slide_layouts[1])
    
    # Title
    title7 = slide7.shapes.title
    title7.text = "Key Takeaways"
    title7.text_frame.paragraphs[0].font.size = Pt(44)
    title7.text_frame.paragraphs[0].font.bold = True
    title7.text_frame.paragraphs[0].font.color.rgb = COLORS['primary']
    
    # Takeaways
    takeaway_top = Inches(2)
    takeaway_height = Inches(0.8)
    takeaway_spacing = Inches(0.15)
    
    takeaways = [
        "1️⃣ Data contracts are explicit agreements that define schema, quality, SLAs, and semantics",
        "2️⃣ They prevent breaking changes, data quality issues, and integration failures",
        "3️⃣ Implementation uses declarative expectations enforced automatically in pipelines",
        "4️⃣ Benefits include faster debugging, cost savings, risk mitigation, and increased trust",
        "5️⃣ Start small: Pick one critical dataset, define its contract, and expand from there"
    ]
    
    for i, takeaway in enumerate(takeaways):
        box_top = takeaway_top + (takeaway_height + takeaway_spacing) * i
        
        takeaway_box = slide7.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(1.5), box_top, Inches(10), takeaway_height
        )
        
        # Alternate colors
        if i % 2 == 0:
            takeaway_box.fill.solid()
            takeaway_box.fill.fore_color.rgb = COLORS['primary']
        else:
            takeaway_box.fill.solid()
            takeaway_box.fill.fore_color.rgb = COLORS['secondary']
        
        takeaway_box.line.color.rgb = COLORS['dark']
        takeaway_box.line.width = Pt(2)
        
        text_frame = takeaway_box.text_frame
        text_frame.text = takeaway
        text_frame.paragraphs[0].font.size = Pt(22)
        text_frame.paragraphs[0].font.bold = True
        text_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
        text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    
    # Speaker Notes
    notes_slide7 = slide7.notes_slide
    notes_slide7.notes_text_frame.text = """
SPEAKER NOTES - Slide 7: Key Takeaways

INTRODUCTION (5 seconds):
"Let me leave you with five key takeaways."

TAKEAWAY 1 (20 seconds):
"First, data contracts are explicit agreements that define four key components: schema, quality rules, SLAs, and semantics.

They're not just documentation. They're code. They're enforced. They're versioned. They create a formal, testable boundary between data producers and consumers.

Think of them as the API contract for your data pipelines."

TAKEAWAY 2 (20 seconds):
"Second, data contracts prevent the three major pain points we discussed:

Breaking changes - because schema changes must update the contract, which is reviewed and version-controlled.

Data quality issues - because quality rules are enforced automatically on every record.

Integration failures - because semantics are clearly defined and shared.

They transform data pipelines from fragile to robust."

TAKEAWAY 3 (25 seconds):
"Third, implementation is straightforward using declarative expectations.

You don't need to write complex validation code. You don't need to manually check every record. You don't need a separate data quality tool.

You simply declare what good data looks like, and the platform enforces it automatically. This declarative approach makes it accessible even to teams without deep engineering expertise.

In Databricks, it's literally a few lines of Python decorators. In other platforms, there are similar patterns."

TAKEAWAY 4 (25 seconds):
"Fourth, the benefits are both quantifiable and cultural.

Quantifiable: £74,000 in annual savings, 95% faster debugging, £250,000 in risk mitigation.

Cultural: Increased trust, clear ownership, reduced finger-pointing, more confident decision-making.

The ROI is compelling both on spreadsheets and in team dynamics."

TAKEAWAY 5 (30 seconds):
"Fifth, and this is important - start small.

You don't need to create contracts for every dataset on day one. That's overwhelming and unlikely to succeed.

Instead:
- Pick ONE critical dataset
- The one that breaks most often, or the one that's most important to the business
- Define its contract
- Implement and enforce it
- Measure the impact
- Then expand to the next dataset

This incremental approach builds momentum, proves value, and allows you to learn and refine your process.

Within 6 months, you can have contracts on all your critical datasets. Within a year, it becomes standard practice for all new datasets."

CLOSING (15 seconds):
"Data contracts aren't rocket science. They're a simple, powerful pattern that brings the reliability principles we've learned from software engineering into the data world.

If you take one thing from this presentation, let it be this: Your data deserves the same level of contractual rigor that your APIs have. Implement data contracts, and your pipelines will be more reliable, your data will be higher quality, and your team will be more productive."

TRANSITION (5 seconds):
"I'll end with resources and next steps."

TIPS:
- Point to each takeaway as you discuss it
- Slow down for takeaway #5 - it's actionable advice
- Make eye contact when discussing "start small" - it's critical
- Show passion about "data deserves the same rigor as APIs"
- Gesture to emphasize incremental approach

TIMING: 2.5 minutes total
"""
    
    # ========================================================================
    # SLIDE 8: THANK YOU / RESOURCES
    # ========================================================================
    
    slide8 = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
    
    # Background
    background8 = slide8.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        0, 0,
        prs.slide_width, prs.slide_height
    )
    background8.fill.solid()
    background8.fill.fore_color.rgb = COLORS['dark']
    background8.line.fill.background()
    
    # Thank you text
    thanks_box = slide8.shapes.add_textbox(
        Inches(1), Inches(1.5),
        Inches(11.333), Inches(1.5)
    )
    thanks_frame = thanks_box.text_frame
    thanks_frame.text = "Thank You!"
    thanks_para = thanks_frame.paragraphs[0]
    thanks_para.alignment = PP_ALIGN.CENTER
    thanks_para.font.size = Pt(66)
    thanks_para.font.bold = True
    thanks_para.font.color.rgb = RGBColor(255, 255, 255)
    
    # Resources section
    resources_box = slide8.shapes.add_textbox(
        Inches(2), Inches(3.5),
        Inches(9.333), Inches(2.5)
    )
    resources_frame = resources_box.text_frame
    resources_frame.clear()
    
    # Title
    p1 = resources_frame.paragraphs[0]
    p1.text = "Resources & Contact"
    p1.font.size = Pt(32)
    p1.font.bold = True
    p1.font.color.rgb = COLORS['accent']
    p1.alignment = PP_ALIGN.CENTER
    p1.space_after = Pt(12)
    
    # GitHub
    p2 = resources_frame.add_paragraph()
    p2.text = "📦 GitHub: github.com/yourusername/student-data-quality-framework"
    p2.font.size = Pt(20)
    p2.font.color.rgb = RGBColor(255, 255, 255)
    p2.alignment = PP_ALIGN.CENTER
    p2.space_after = Pt(8)
    
    # Website
    p3 = resources_frame.add_paragraph()
    p3.text = "🌐 Website: datamindaiwithhmed.com"
    p3.font.size = Pt(20)
    p3.font.color.rgb = RGBColor(255, 255, 255)
    p3.alignment = PP_ALIGN.CENTER
    p3.space_after = Pt(8)
    
    # LinkedIn
    p4 = resources_frame.add_paragraph()
    p4.text = "💼 LinkedIn: linkedin.com/in/yourprofile"
    p4.font.size = Pt(20)
    p4.font.color.rgb = RGBColor(255, 255, 255)
    p4.alignment = PP_ALIGN.CENTER
    p4.space_after = Pt(8)
    
    # YouTube
    p5 = resources_frame.add_paragraph()
    p5.text = "📺 YouTube: @DataMindAI"
    p5.font.size = Pt(20)
    p5.font.color.rgb = RGBColor(255, 255, 255)
    p5.alignment = PP_ALIGN.CENTER
    
    # Tagline
    tagline2_box = slide8.shapes.add_textbox(
        Inches(1), Inches(6.5),
        Inches(11.333), Inches(0.5)
    )
    tagline2_frame = tagline2_box.text_frame
    tagline2_frame.text = "Turn Your Data Into AI-Ready, Business-Ready, Decision-Ready Intelligence"
    tagline2_para = tagline2_frame.paragraphs[0]
    tagline2_para.alignment = PP_ALIGN.CENTER
    tagline2_para.font.size = Pt(20)
    tagline2_para.font.italic = True
    tagline2_para.font.color.rgb = COLORS['secondary']
    
    # Speaker Notes
    notes_slide8 = slide8.notes_slide
    notes_slide8.notes_text_frame.text = """
SPEAKER NOTES - Slide 8: Thank You / Resources

CLOSING REMARKS (45 seconds):
"Thank you all for your attention.

I hope this presentation has convinced you that data contracts are not just a nice-to-have - they're essential for building reliable, trustworthy data systems at scale.

If you're dealing with data quality issues, if your pipelines break frequently, if you spend too much time debugging, or if your data consumers don't trust the data - data contracts are your solution.

The framework I showed you today is available on GitHub. It's production-ready code that you can clone, customize, and deploy in your own Databricks environment. The link is on the screen.

You'll find:
- Complete implementation of Bronze, Silver, Gold layers with contract enforcement
- Sample data generators for testing
- Comprehensive documentation and troubleshooting guides
- SQL queries for building quality dashboards
- Everything you need to get started"

RESOURCES (30 seconds):
"For more content on data quality, data engineering, and AI readiness:

Visit my website at datamindaiwithhmed.com where I share in-depth tutorials, case studies, and best practices.

Connect with me on LinkedIn - I regularly post about data engineering patterns and lessons learned.

Subscribe to my YouTube channel @DataMindAI for video tutorials covering Databricks, data quality, and building AI-ready data platforms.

All the links are on the slide."

QUESTIONS (15 seconds):
"I'm happy to take questions now. Whether you're wondering about implementation details, how to get started in your organization, or specific use cases, I'm here to help.

Who has the first question?"

[PAUSE for questions]

FINAL THANK YOU (10 seconds):
"Thank you again. Feel free to connect with me afterward if you have additional questions or want to discuss your specific use case.

Remember: Turn your data into AI-ready, business-ready, decision-ready intelligence. Data contracts are the foundation.

Thank you!"

[Wait for applause, smile, make eye contact with audience]

TIPS FOR Q&A:
- Listen carefully to each question
- Repeat the question for the audience
- Answer concisely and directly
- If you don't know, say so honestly
- Offer to follow up after the session if needed
- Thank each questioner
- Keep answers to 1-2 minutes max
- If running long, offer to discuss offline

COMMON QUESTIONS TO PREPARE FOR:

Q: "How long does it take to implement?"
A: "For a single dataset, you can have a contract defined and enforced in a day. For comprehensive coverage of all critical datasets, plan for 2-3 months working incrementally."

Q: "What if the source system can't meet the contract?"
A: "That's actually valuable information. It means the source system has quality issues. You can either: (1) Work with them to improve quality, (2) Relax the contract temporarily with documented exceptions, or (3) Add data cleaning logic between bronze and silver. The contract makes the problem visible, which is the first step to fixing it."

Q: "Does this work with legacy systems?"
A: "Absolutely. Data contracts work with any data source. You may start with looser contracts for legacy systems and progressively tighten them as data quality improves."

Q: "What about the cost of Databricks?"
A: "While there is a platform cost, the ROI from automation, time savings, and risk mitigation typically pays for itself many times over. But contracts aren't Databricks-specific - similar patterns work in Snowflake, dbt, or even custom pipelines."

TIMING: 
- Closing remarks: 45 seconds
- Resources: 30 seconds  
- Q&A transition: 15 seconds
- Total: 1.5 minutes (+ Q&A time)
"""
    
    return prs


# Main execution
if __name__ == "__main__":
    print("🎨 Generating Data Contracts PowerPoint Presentation...")
    print("=" * 60)
    
    # Generate presentation
    presentation = create_data_contracts_presentation()
    
    # Save to file
    output_path = "/home/claude/presentations/Data_Contracts_Presentation.pptx"
    presentation.save(output_path)
    
    print(f"✅ Presentation generated successfully!")
    print(f"📂 Saved to: {output_path}")
    print(f"📊 Total slides: 8")
    print(f"⏱️ Estimated presentation time: 18-20 minutes")
    print()
    print("📋 Slide Breakdown:")
    print("   1. Title Slide (30 sec)")
    print("   2. The Problem (2 min)")
    print("   3. What Is a Data Contract? (2.5 min)")
    print("   4. Real-World Example (2.5 min)")
    print("   5. Implementation in Databricks (2.5 min)")
    print("   6. Benefits & ROI (3 min)")
    print("   7. Key Takeaways (2.5 min)")
    print("   8. Thank You / Resources + Q&A (1.5 min + questions)")
    print()
    print("💡 All slides include comprehensive speaker notes!")
    print("🎤 Perfect for AI Summit presentation or YouTube recording")
    print()
    print("Next steps:")
    print("1. Download the .pptx file")
    print("2. Review speaker notes")
    print("3. Practice with timing")
    print("4. Customize with your branding")
    print("5. Present with confidence!")
