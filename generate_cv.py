import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Custom canvas that performs two-pass rendering to dynamically compute
    and display the total page count in the footer.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        
        # Color Palette
        text_muted = colors.HexColor("#64748b")  # slate-500
        border_color = colors.HexColor("#e2e8f0")  # slate-200
        
        # Document Dimensions
        page_width, page_height = letter
        
        # Footer
        self.setFont("Helvetica", 8.5)
        self.setFillColor(text_muted)
        
        # Determine language for footer text
        lang = getattr(self, "lang_code", "PT")
        if lang == "EN":
            page_text = f"Page {self._pageNumber} of {page_count}"
            self.drawString(42, 30, "Paulo Aragão — Game Developer")
        else:
            page_text = f"Página {self._pageNumber} de {page_count}"
            self.drawString(42, 30, "Paulo Aragão — Desenvolvedor de Jogos")
            
        self.drawRightString(page_width - 42, 30, page_text)
        
        # Subtle horizontal divider above footer
        self.setStrokeColor(border_color)
        self.setLineWidth(0.5)
        self.line(42, 42, page_width - 42, 42)
        
        self.restoreState()


def create_section_header(title, width):
    """
    Creates a clean section heading with a bottom border spanning the full width.
    """
    p = Paragraph(f"<b>{title.upper()}</b>", ParagraphStyle(
        'SectionHeader',
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=13,
        textColor=colors.HexColor("#0f172a"),  # slate-900
        spaceBefore=0,
        spaceAfter=0
    ))
    
    t = Table([[p]], colWidths=[width])
    t.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 1.25, colors.HexColor("#0d9488")),  # teal-600 accent color
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    return KeepTogether([Spacer(1, 10), t, Spacer(1, 6)])


def create_job_entry(title, company, date_range, description_bullets, tech_stack=None, width=528):
    """
    Creates a standardized experience block containing job info and bullet points.
    """
    story_items = []
    
    # Header: Job Title (Left) & Date Range (Right)
    p_title = Paragraph(f"<b>{title}</b>", ParagraphStyle(
        'JobTitle',
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=11.5,
        textColor=colors.HexColor("#0f172a")
    ))
    p_date = Paragraph(f"<font color='#64748b'><b>{date_range}</b></font>", ParagraphStyle(
        'JobDate',
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        alignment=2  # Right aligned
    ))
    
    t_header = Table([[p_title, p_date]], colWidths=[width * 0.7, width * 0.3])
    t_header.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
    ]))
    story_items.append(t_header)
    
    # Company Subtitle
    p_company = Paragraph(f"<font color='#0d9488'><b>{company}</b></font>", ParagraphStyle(
        'JobCompany',
        fontName='Helvetica',
        fontSize=9,
        leading=11,
    ))
    story_items.append(p_company)
    story_items.append(Spacer(1, 3))
    
    # Bullets
    bullet_style = ParagraphStyle(
        'JobBullet',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12.5,
        textColor=colors.HexColor("#334155"),
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=1
    )
    for bullet in description_bullets:
        story_items.append(Paragraph(f"&bull; {bullet}", bullet_style))
        
    # Tech Stack
    if tech_stack:
        label = "Tech Stack" if "Remote" in company or "Games" in company or "Studio" in company or "UFRN" in company else "Tecnologias"
        # Wait, let's keep it simple: we can pass a language variable or check it.
        # But wait, to be safe, we can just write "Tecnologias" or "Tech Stack" depending on lang.
        # Let's make it simpler, we can determine the label in the caller.
        
        p_tech = Paragraph(f"<b>{tech_stack}</b>", ParagraphStyle(
            'JobTech',
            fontName='Helvetica',
            fontSize=8,
            leading=10.5,
            textColor=colors.HexColor("#475569")
        ))
        story_items.append(Spacer(1, 2))
        story_items.append(p_tech)
        
    story_items.append(Spacer(1, 8))
    return KeepTogether(story_items)


def build_pdf(filename, lang="PT"):
    # Target Width: Letter width (612) - Margins (42 * 2) = 528
    doc_width = 528
    
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=42,
        rightMargin=42,
        topMargin=42,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Data Definitions based on Language
    if lang == "PT":
        summary_text = (
            "Desenvolvedor de Jogos especializado na <b>Unity Engine</b>, com sólida formação acadêmica "
            "e mais de 5 anos de experiência prática no desenvolvimento de jogos móveis, PC e mundos virtuais no Roblox. "
            "Graduado em <b>Tecnologia da Informação</b> pela UFRN, com especializações em Jogos Digitais e Inteligência Computacional. "
            "Histórico comprovado de criação de mecânicas de gameplay, sistemas de missões, integrações de backend/APIs "
            "e modelagem de ambientes 3D, unindo expertise técnica e visão criativa para entregar experiências de entretenimento imersivas."
        )
        
        sections = {
            "summary": "Perfil Profissional",
            "experience": "Experiência Profissional & Projetos",
            "skills": "Habilidades & Tecnologias",
            "education": "Educação"
        }
        
        tech_label = "Tecnologias"
        
        jobs = [
            {
                "title": "Desenvolvedor de Jogos (Unity)",
                "company": "Tapps Games (São Paulo / Remoto)",
                "date": "Agosto de 2024 – Presente",
                "bullets": [
                    "Desenvolvimento de novas funcionalidades e otimização de mecânicas de gameplay para o jogo <i>Card Guardians</i>, um RPG roguelike de batalha de cartas de grande sucesso para dispositivos móveis.",
                    "Implementação de sistemas de balanceamento de cartas, mecânicas de deck-building e melhoria da experiência de usuário (UX).",
                    "Colaboração com equipes multidisciplinares (artistas, designers e produtores) para planejar e executar atualizações constantes do produto."
                ],
                "tech": "Unity, C#, Git, Programação Orientada a Objetos, Mobile Game Dev."
            },
            {
                "title": "Desenvolvedor Roblox (Lua)",
                "company": "Red Twig Game Studio (Remoto)",
                "date": "Maio de 2024 – Agosto de 2024",
                "bullets": [
                    "Desenvolvimento do jogo oficial <i>Color Heroes by Faber-Castell</i> na plataforma Roblox.",
                    "Programação de mecânicas de jogo complexas, sistemas de missões interativas, lógica de progressão e interfaces de usuário dinâmicas em Lua.",
                    "Otimização de performance no lado do cliente e do servidor para garantir uma experiência fluida para milhares de jogadores simultâneos."
                ],
                "tech": "Roblox Studio, Luau, Game Design, Controle de Versão, Otimização de Jogos."
            },
            {
                "title": "Desenvolvedor de Jogos Unity & Back-end",
                "company": "Estante Mágica (Rio de Janeiro / Remoto)",
                "date": "Agosto de 2022 – Dezembro de 2023",
                "bullets": [
                    "Desenvolvimento de um jogo móvel educativo completo onde crianças criam histórias, personalizam avatares e jogam minijogos interativos.",
                    "Atuação integral no desenvolvimento front-end (Unity/C#) e integração com serviços back-end, incluindo microsserviços, APIs RESTful e bancos de dados SQL/NoSQL.",
                    "Publicação, manutenção e monitoramento de atualizações nas lojas de aplicativos Google Play e Apple App Store."
                ],
                "tech": "Unity, C#, REST APIs, Microsserviços, Integração de Banco de Dados, Mobile Publishing."
            },
            {
                "title": "Desenvolvedor Unity & Soluções em IA",
                "company": "Pandora Game Studio (Fortaleza / Híbrido)",
                "date": "Agosto de 2021 – Julho de 2022",
                "bullets": [
                    "Desenvolvimento rápido de múltiplos protótipos de jogos hiper-casuais em Unity, com foco em testes rápidos de mercado e retenção de usuários.",
                    "Desenvolvimento e integração de algoritmos de inteligência artificial simples para caminhos de NPCs e tomadas de decisão.",
                    "Análise de dados de telemetria e comportamento dos jogadores para refinar o design de fases e a dificuldade do jogo."
                ],
                "tech": "Unity, C#, Inteligência Artificial, Análise de Dados de Jogos, Prototipagem Rápida."
            },
            {
                "title": "Desenvolvedor de Ambientes 3D (Projeto de Extensão)",
                "company": "Universidade Federal do Rio Grande do Norte (UFRN)",
                "date": "Junho de 2019 – Dezembro de 2020",
                "bullets": [
                    "Participação no projeto de extensão acadêmica focado na criação de um MMORPG ambientado no campus físico da UFRN.",
                    "Modelagem 3D, texturização e level design de cenários e edifícios, replicando com extrema fidelidade os espaços reais da universidade.",
                    "Otimização de malhas 3D e texturas para carregamento eficiente em tempo real no motor de jogos."
                ],
                "tech": "Blender, Unity, Modelagem 3D, Texturização, Level Design."
            },
            {
                "title": "Desenvolvedor de Jogos & Game Designer",
                "company": "Soul of Stones (Projeto Autoral Independente)",
                "date": "Projeto Pessoal",
                "bullets": [
                    "Idealização e desenvolvimento de um jogo de cartas digital estratégico com mecânicas multiplayer competitivas online.",
                    "Implementação de sistemas de rede, banco de dados para inventários de jogadores e balanceamento matemático de cartas.",
                    "Gestão de ciclo de desenvolvimento completo, desde a arte conceitual até a distribuição na plataforma GameJolt."
                ],
                "tech": "Unity, C#, Game Design, Sistemas Multiplayer, Lógica de Redes, GameJolt API."
            }
        ]
        
        education = [
            {
                "degree": "Bacharelado em Tecnologia da Informação",
                "school": "Universidade Federal do Rio Grande do Norte (UFRN)",
                "date": "Janeiro de 2017 – Abril de 2021"
            },
            {
                "degree": "Programa de Estudos Secundários (PES) — Jogos Digitais",
                "school": "Universidade Federal do Rio Grande do Norte (UFRN)",
                "date": "Janeiro de 2017 – Abril de 2021"
            },
            {
                "degree": "Programa de Estudos Secundários (PES) — Inteligência Computacional",
                "school": "Universidade Federal do Rio Grande do Norte (UFRN)",
                "date": "Janeiro de 2017 – Abril de 2021"
            }
        ]
        
        skills_data = [
            ("Motores de Jogos", "Unity (C#), Godot, Roblox Studio (Lua)"),
            ("Linguagens", "C#, Python, Lua, SQL, HTML/CSS"),
            ("IA & Ciência de Dados", "Scikit-learn, Pandas, Keras, Algoritmos de Busca"),
            ("Ferramentas Criativas", "Blender (Modelagem 3D), Photoshop (Arte 2D)"),
            ("Metodologias", "Metodologias Ágeis (Scrum), Mobile-First, Git/GitHub, Integração de APIs")
        ]
        
    else:  # English
        summary_text = (
            "Game Developer specializing in the <b>Unity Engine</b>, with a solid academic background "
            "and over 5 years of practical experience developing mobile games, PC games, and virtual worlds on Roblox. "
            "Holder of a Bachelor's degree in <b>Information Technology</b> from UFRN, with specializations in Digital Games and Computational Intelligence. "
            "Proven track record in developing gameplay mechanics, mission systems, backend/API integrations, "
            "and 3D environments, blending technical expertise with creative vision to deliver immersive entertainment experiences."
        )
        
        sections = {
            "summary": "Professional Summary",
            "experience": "Professional Experience & Projects",
            "skills": "Skills & Technologies",
            "education": "Education"
        }
        
        tech_label = "Tech Stack"
        
        jobs = [
            {
                "title": "Game Developer (Unity)",
                "company": "Tapps Games (São Paulo / Remote)",
                "date": "August 2024 – Present",
                "bullets": [
                    "Developing new features and optimizing gameplay mechanics for <i>Card Guardians</i>, a highly successful roguelike card battle RPG for mobile devices.",
                    "Implementing card balance systems, deck-building mechanics, and enhancing general user experience (UX).",
                    "Collaborating with cross-functional teams (artists, designers, and producers) to plan and execute regular product updates."
                ],
                "tech": "Unity, C#, Git, Object-Oriented Programming, Mobile Game Dev."
            },
            {
                "title": "Roblox Developer (Lua)",
                "company": "Red Twig Game Studio (Remote)",
                "date": "May 2024 – August 2024",
                "bullets": [
                    "Developed the official <i>Color Heroes by Faber-Castell</i> game experience on the Roblox platform.",
                    "Programmed complex gameplay mechanics, interactive quest systems, progression logic, and dynamic user interfaces using Lua.",
                    "Optimized client-side and server-side performance to ensure smooth experiences for thousands of concurrent players."
                ],
                "tech": "Roblox Studio, Luau, Game Design, Version Control, Game Optimization."
            },
            {
                "title": "Unity & Back-end Developer",
                "company": "Estante Mágica (Rio de Janeiro / Remote)",
                "date": "August 2022 – December 2023",
                "bullets": [
                    "Developed a complete educational mobile game where children create stories, customize avatars, and play interactive minigames.",
                    "Worked across front-end development (Unity/C#) and backend integration, including microservices, RESTful APIs, and SQL/NoSQL databases.",
                    "Published, maintained, and monitored updates on Google Play and Apple App Store."
                ],
                "tech": "Unity, C#, REST APIs, Microservices, Database Integration, Mobile Publishing."
            },
            {
                "title": "Unity Developer & AI Solutions",
                "company": "Pandora Game Studio (Fortaleza / Hybrid)",
                "date": "August 2021 – July 2022",
                "bullets": [
                    "Rapidly prototyped multiple hyper-casual games in Unity, focusing on fast market testing and user retention.",
                    "Designed and integrated lightweight artificial intelligence algorithms for NPC pathfinding and decision making.",
                    "Analyzed telemetry and player behavior data to refine level design and game difficulty curve."
                ],
                "tech": "Unity, C#, Artificial Intelligence, Game Analytics, Rapid Prototyping."
            },
            {
                "title": "3D Environment Developer (Extension Project)",
                "company": "Federal University of Rio Grande do Norte (UFRN)",
                "date": "June 2019 – December 2020",
                "bullets": [
                    "Participated in the academic extension project focused on creating a campus MMORPG modeled after the physical UFRN campus.",
                    "Performed 3D modeling, texturing, and level design of environments and buildings with extreme fidelity to the real campus.",
                    "Optimized 3D meshes and texture resolution for efficient real-time rendering in-engine."
                ],
                "tech": "Blender, Unity, 3D Modeling, Texturing, Level Design."
            },
            {
                "title": "Game Developer & Game Designer",
                "company": "Soul of Stones (Independent Project)",
                "date": "Personal Project",
                "bullets": [
                    "Designed and developed a digital strategic card game with competitive online multiplayer mechanics.",
                    "Implemented network systems, database management for player inventories, and mathematical card balancing.",
                    "Managed the complete product development lifecycle, from conceptual art to release on the GameJolt platform."
                ],
                "tech": "Unity, C#, Game Design, Multiplayer Systems, Network Logic, GameJolt API."
            }
        ]
        
        education = [
            {
                "degree": "Bachelor's Degree in Information Technology",
                "school": "Federal University of Rio Grande do Norte (UFRN)",
                "date": "January 2017 – April 2021"
            },
            {
                "degree": "Secondary Studies Program (PES) — Digital Games",
                "school": "Federal University of Rio Grande do Norte (UFRN)",
                "date": "January 2017 – April 2021"
            },
            {
                "degree": "Secondary Studies Program (PES) — Computational Intelligence",
                "school": "Federal University of Rio Grande do Norte (UFRN)",
                "date": "January 2017 – April 2021"
            }
        ]
        
        skills_data = [
            ("Game Engines", "Unity (C#), Godot, Roblox Studio (Lua)"),
            ("Languages", "C#, Python, Lua, SQL, HTML/CSS"),
            ("AI & Data Science", "Scikit-learn, Pandas, Keras, Search Algorithms"),
            ("Creative Tools", "Blender (3D Modeling), Photoshop (2D Art)"),
            ("Methodologies", "Agile Methodologies (Scrum), Mobile-First, Git/GitHub, API Integration")
        ]

    # --- Layout Setup ---
    story = []
    
    # 1. Header (Name, Subtitle, Contact Info in 2 Columns)
    p_name = Paragraph("Paulo Aragão", ParagraphStyle(
        'HeaderName',
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor("#0f172a")
    ))
    
    p_subtitle = Paragraph("DEVELOPER DE JOGOS &bull; UNITY & ROBLOX" if lang == "PT" else "GAME DEVELOPER &bull; UNITY & ROBLOX", ParagraphStyle(
        'HeaderSubtitle',
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#0d9488"), # teal-600
        spaceBefore=3
    ))
    
    # Location Label
    loc_text = "Fortaleza, CE, Brasil" if lang == "PT" else "Fortaleza, CE, Brazil"
    
    # Right Column Contact Text with Clickable Links
    contact_lines = [
        f"📩 <a href='mailto:paulotorres12@gmail.com'><font color='#0d9488'>paulotorres12@gmail.com</font></a>",
        f"📍 {loc_text}",
        f"🔗 <a href='https://Paulo-Aragao.github.io'><font color='#0d9488'>Paulo-Aragao.github.io</font></a>",
        f"💼 <a href='https://www.linkedin.com/in/paulo-arag%C3%A3o-0b0131191/'><font color='#0d9488'>linkedin.com/in/paulo-aragao</font></a>",
        f"🐙 <a href='https://github.com/Paulo-Aragao'><font color='#0d9488'>github.com/Paulo-Aragao</font></a>"
    ]
    
    p_contact = Paragraph("<br/>".join(contact_lines), ParagraphStyle(
        'HeaderContact',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12.5,
        textColor=colors.HexColor("#475569"),
        alignment=2 # Right aligned
    ))
    
    # Header Table - We pass raw Paragraph flowables (ReportLab handles lists of flowables natively)
    t_header = Table([[[p_name, p_subtitle], p_contact]], colWidths=[doc_width * 0.58, doc_width * 0.42])
    t_header.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(t_header)
    
    # 2. Professional Summary
    story.append(create_section_header(sections["summary"], doc_width))
    p_summary = Paragraph(summary_text, ParagraphStyle(
        'Summary',
        fontName='Helvetica',
        fontSize=9,
        leading=13.5,
        textColor=colors.HexColor("#334155")
    ))
    story.append(p_summary)
    
    # 3. Skills
    story.append(create_section_header(sections["skills"], doc_width))
    
    # We display skills in a clean table format
    skills_table_data = []
    for category, items in skills_data:
        p_cat = Paragraph(f"<b>{category}:</b>", ParagraphStyle(
            'SkillCat',
            fontName='Helvetica-Bold',
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor("#0f172a")
        ))
        p_items = Paragraph(items, ParagraphStyle(
            'SkillItems',
            fontName='Helvetica',
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor("#334155")
        ))
        skills_table_data.append([p_cat, p_items])
        
    t_skills = Table(skills_table_data, colWidths=[doc_width * 0.25, doc_width * 0.75])
    t_skills.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(t_skills)
    
    # 4. Experience & Projects
    story.append(create_section_header(sections["experience"], doc_width))
    for job in jobs:
        formatted_tech = f"<b>{tech_label}:</b> {job['tech']}"
        story.append(create_job_entry(
            title=job["title"],
            company=job["company"],
            date_range=job["date"],
            description_bullets=job["bullets"],
            tech_stack=formatted_tech,
            width=doc_width
        ))
        
    # 5. Education
    story.append(create_section_header(sections["education"], doc_width))
    edu_style_title = ParagraphStyle(
        'EduTitle',
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11.5,
        textColor=colors.HexColor("#0f172a")
    )
    edu_style_details = ParagraphStyle(
        'EduDetails',
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#334155")
    )
    edu_style_date = ParagraphStyle(
        'EduDate',
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#64748b"),
        alignment=2
    )
    
    for edu in education:
        p_edu_title = Paragraph(edu["degree"], edu_style_title)
        p_edu_school = Paragraph(f"<font color='#0d9488'>{edu['school']}</font>", edu_style_details)
        p_edu_date = Paragraph(edu["date"], edu_style_date)
        
        t_edu = Table([[[p_edu_title, p_edu_school], p_edu_date]], colWidths=[doc_width * 0.7, doc_width * 0.3])
        t_edu.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('LEFTPADDING', (0,0), (-1,-1), 0),
            ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 2),
            ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ]))
        story.append(KeepTogether([t_edu, Spacer(1, 4)]))

    # --- Build Document ---
    # Attach language code to the canvas class dynamically so it renders the correct footer labels
    def make_canvas(*args, **kwargs):
        canvas_obj = NumberedCanvas(*args, **kwargs)
        canvas_obj.lang_code = lang
        return canvas_obj
        
    doc.build(story, canvasmaker=make_canvas)
    print(f"Successfully generated PDF: {filename}")


if __name__ == "__main__":
    # Generate both Portuguese and English versions of the Resume
    build_pdf("Curriculum_Paulo_Aragao_PT.pdf", lang="PT")
    build_pdf("Resume_Paulo_Aragao_EN.pdf", lang="EN")
