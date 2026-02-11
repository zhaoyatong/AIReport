from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.oxml.ns import qn
from bs4 import BeautifulSoup, Tag
import re
from typing import Optional, Dict, Any
from docx.enum.text import WD_ALIGN_PARAGRAPH
from io import BytesIO


class HtmlToWordConverter:
    """
    将HTML转换为Word文档的工具类。
    支持标题、段落、列表、表格及基本样式（加粗、颜色、字号等）。
    """

    @staticmethod
    def convert(html_content: str, output_path: str = "output.docx", default_font: str = "宋体", default_font_size: Pt = Pt(12)) -> Document:
        """
        将HTML内容转换为Word文档

        Args:
            html_content: HTML字符串
            output_path: 输出文件路径
            default_font: 默认中文字体
            default_font_size: 默认字体大小

        Returns:
            生成的Document对象
        """
        # 创建新文档
        doc = Document()
        HtmlToWordConverter._set_document_font(doc, default_font, default_font_size)

        # 解析HTML
        soup = BeautifulSoup(html_content, 'html.parser')

        # 处理body内容
        body = soup.body if soup.body else soup
        for element in body.children:
            if isinstance(element, Tag):
                HtmlToWordConverter._process_element(doc, element, default_font, default_font_size)

        # 保存文档
        doc.save(output_path)
        print(f"转换完成！文档已保存至: {output_path}")
        return doc

    @staticmethod
    def convert_to_bytes(html_content: str, default_font: str = "宋体", default_font_size: Pt = Pt(12)) -> bytes:
        """
        将HTML内容转换为Word文档字节流

        Args:
            html_content: HTML字符串
            default_font: 默认中文字体
            default_font_size: 默认字体大小

        Returns:
            生成的Word文档字节流
        """
        # 创建新文档
        doc = Document()
        HtmlToWordConverter._set_document_font(doc, default_font, default_font_size)

        # 解析HTML
        soup = BeautifulSoup(html_content, 'html.parser')

        # 处理body内容
        body = soup.body if soup.body else soup
        for element in body.children:
            if isinstance(element, Tag):
                HtmlToWordConverter._process_element(doc, element, default_font, default_font_size)

        # 将文档写入字节流
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def convert_to_stream(html_content: str, default_font: str = "宋体", default_font_size: Pt = Pt(12)) -> BytesIO:
        """
        将HTML内容转换为Word文档字节流对象

        Args:
            html_content: HTML字符串
            default_font: 默认中文字体
            default_font_size: 默认字体大小

        Returns:
            生成的Word文档字节流对象
        """
        # 创建新文档
        doc = Document()
        HtmlToWordConverter._set_document_font(doc, default_font, default_font_size)

        # 解析HTML
        soup = BeautifulSoup(html_content, 'html.parser')

        # 处理body内容
        body = soup.body if soup.body else soup
        for element in body.children:
            if isinstance(element, Tag):
                HtmlToWordConverter._process_element(doc, element, default_font, default_font_size)

        # 将文档写入字节流
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer

    @staticmethod
    def _set_document_font(doc, default_font: str = "宋体", default_font_size: Pt = Pt(12)):
        """设置文档默认字体"""
        # 设置正文默认字体
        style = doc.styles['Normal']
        style.font.name = default_font
        style._element.rPr.rFonts.set(qn('w:eastAsia'), default_font)
        style.font.size = default_font_size
        
        # 设置标题样式字体
        for i in range(1, 10):
            try:
                heading_style = doc.styles[f'Heading {i}']
                heading_style.font.name = default_font
                heading_style._element.rPr.rFonts.set(qn('w:eastAsia'), default_font)
                heading_style.font.size = default_font_size
            except KeyError:
                # 某些样式可能不存在，跳过
                pass

    @staticmethod
    def _process_element(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context: Dict[str, Any] = None):
        """
        处理HTML元素

        Args:
            doc: Document对象
            element: BeautifulSoup Tag对象
            default_font: 默认字体
            default_font_size: 默认字体大小
            parent_paragraph: 父段落（用于内联元素）
            context: 上下文信息（如列表层级等）
        """
        if context is None:
            context = {}

        handlers = {
            'h1': HtmlToWordConverter._handle_heading,
            'h2': HtmlToWordConverter._handle_heading,
            'h3': HtmlToWordConverter._handle_heading,
            'h4': HtmlToWordConverter._handle_heading,
            'h5': HtmlToWordConverter._handle_heading,
            'h6': HtmlToWordConverter._handle_heading,
            'p': HtmlToWordConverter._handle_paragraph,
            'ul': HtmlToWordConverter._handle_list,
            'ol': HtmlToWordConverter._handle_list,
            'li': HtmlToWordConverter._handle_list_item,
            'table': HtmlToWordConverter._handle_table,
            'tr': HtmlToWordConverter._handle_table_row,
            'th': HtmlToWordConverter._handle_table_cell,
            'td': HtmlToWordConverter._handle_table_cell,
            'strong': HtmlToWordConverter._handle_inline,
            'b': HtmlToWordConverter._handle_inline,
            'em': HtmlToWordConverter._handle_inline,
            'i': HtmlToWordConverter._handle_inline,
            'u': HtmlToWordConverter._handle_inline,
            'span': HtmlToWordConverter._handle_inline,
            'br': HtmlToWordConverter._handle_break,
        }

        handler = handlers.get(element.name)
        if handler:
            handler(doc, element, default_font, default_font_size, parent_paragraph, context)
        else:
            # 默认处理：作为段落处理或跳过
            if element.name not in ['script', 'style', 'meta']:
                HtmlToWordConverter._handle_unknown(doc, element, default_font, default_font_size, parent_paragraph, context)

    @staticmethod
    def _handle_heading(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context=None):
        """处理标题 (h1-h6)"""
        level = int(element.name[1])  # 提取标题级别
        
        # 创建普通段落而不是使用内置标题样式，以确保字体一致性
        para = doc.add_paragraph()

        # 处理标题内容（包括内联元素）
        HtmlToWordConverter._process_inline_content(doc, element, para, default_font, default_font_size)

        # 提取样式
        styles = HtmlToWordConverter._parse_css_styles(element.get('style', ''))
        
        # 应用自定义样式
        HtmlToWordConverter._apply_styles_to_paragraph(para, styles)
        
        # 应用标题特有的格式
        para.style = f'Heading {level}'
        # 确保标题段落使用正确的字体
        for run in para.runs:
            run.font.name = default_font
            run._element.rPr.rFonts.set(qn('w:eastAsia'), default_font)

        # 设置段落间距
        para.paragraph_format.space_before = Pt(24)
        para.paragraph_format.space_after = Pt(12)

    @staticmethod
    def _handle_paragraph(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context=None):
        """处理段落"""
        # 创建段落
        para = doc.add_paragraph()

        # 处理段落内所有内容
        HtmlToWordConverter._process_inline_content(doc, element, para, default_font, default_font_size)

        # 应用段落样式
        styles = HtmlToWordConverter._parse_css_styles(element.get('style', ''))
        HtmlToWordConverter._apply_styles_to_paragraph(para, styles)

        # 设置行高和间距
        para.paragraph_format.line_height = 1.6
        para.paragraph_format.space_after = Pt(12)

    @staticmethod
    def _handle_list(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context=None):
        """处理列表 (ul/ol)"""
        if context is None:
            context = {}

        list_level = context.get('list_level', 0)
        is_ordered = element.name == 'ol'

        # 更新上下文
        new_context = context.copy()
        new_context.update({
            'list_level': list_level + 1,
            'is_ordered': is_ordered,
            'list_index': 1  # 用于有序列表编号
        })

        # 处理列表项
        for li in element.find_all('li', recursive=False):
            HtmlToWordConverter._process_element(doc, li, default_font, default_font_size, None, new_context)
            if is_ordered:
                new_context['list_index'] += 1

    @staticmethod
    def _handle_list_item(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context=None):
        """处理列表项"""
        list_level = context.get('list_level', 1) if context else 1
        is_ordered = context.get('is_ordered', False) if context else False

        # 确定列表样式
        if is_ordered:
            if list_level == 1:
                style_name = 'List Number'
            elif list_level == 2:
                style_name = 'List Number 2'
            else:
                style_name = 'List Number 3'
        else:
            if list_level == 1:
                style_name = 'List Bullet'
            elif list_level == 2:
                style_name = 'List Bullet 2'
            else:
                style_name = 'List Bullet 3'

        # 添加列表项段落
        para = doc.add_paragraph(style=style_name)

        # 设置缩进
        para.paragraph_format.left_indent = Inches(0.25 * (list_level - 1))

        # 处理列表项内容
        HtmlToWordConverter._process_inline_content(doc, element, para, default_font, default_font_size)

    @staticmethod
    def _handle_table(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context=None):
        """处理表格"""
        # 计算表格行列数，考虑合并单元格
        rows = element.find_all('tr')
        if not rows:
            return

        # 计算实际需要的行列数
        row_count = len(rows)
        col_count = HtmlToWordConverter._calculate_column_count(rows)

        # 创建Word表格
        table = doc.add_table(rows=row_count, cols=col_count)
        table.style = 'Light Grid Accent 1'

        # 初始化单元格占用情况跟踪
        cell_occupancy = [[False for _ in range(col_count)] for _ in range(row_count)]

        # 处理每一行
        for i, row in enumerate(rows):
            row_context = {'row_index': i, 'is_header_row': False, 'cell_occupancy': cell_occupancy, 'col_count': col_count}
            HtmlToWordConverter._process_element(doc, row, default_font, default_font_size, None, row_context)

    @staticmethod
    def _handle_table_row(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context=None):
        """处理表格行"""
        if not doc.tables:
            return

        table = doc.tables[-1]
        row_idx = context.get('row_index', 0) if context else 0
        cell_occupancy = context.get('cell_occupancy', []) if context else []
        col_count = context.get('col_count', 0) if context else 0

        # 处理每个单元格
        cells = element.find_all(['td', 'th'])
        cell_idx = 0  # 实际单元格索引（考虑合并的占位）
        
        for cell in cells:
            # 跳过已被合并占用的单元格位置
            while cell_idx < col_count and cell_occupancy and cell_occupancy[row_idx][cell_idx]:
                cell_idx += 1
                
            if cell_idx < len(table.rows[row_idx].cells):
                cell_context = {
                    'is_header': cell.name == 'th',
                    'row_idx': row_idx,
                    'col_idx': cell_idx,
                    'cell_occupancy': cell_occupancy,
                    'table': table
                }
                HtmlToWordConverter._process_element(doc, cell, default_font, default_font_size, None, cell_context)
                cell_idx += 1

    @staticmethod
    def _handle_table_cell(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context=None):
        """处理表格单元格"""
        if not doc.tables:
            return

        table = context.get('table') if context else doc.tables[-1]
        row_idx = context.get('row_idx', 0) if context else 0
        col_idx = context.get('col_idx', 0) if context else 0
        cell_occupancy = context.get('cell_occupancy', []) if context else []
        
        # 获取单元格的合并属性
        colspan = int(element.get('colspan', '1'))
        rowspan = int(element.get('rowspan', '1'))
        
        # 获取Word中的对应单元格
        cell = table.cell(row_idx, col_idx)
        
        # 如果有合并，处理单元格合并
        if colspan > 1 or rowspan > 1:
            # 确保不会超出边界
            end_row = min(row_idx + rowspan - 1, len(table.rows) - 1)
            end_col = min(col_idx + colspan - 1, len(table.columns) - 1)
            
            # 合并单元格
            cell = table.cell(row_idx, col_idx)
            end_cell = table.cell(end_row, end_col)
            cell.merge(end_cell)
            
            # 标记被合并的单元格位置
            if cell_occupancy:
                for r in range(row_idx, min(row_idx + rowspan, len(cell_occupancy))):
                    for c in range(col_idx, min(col_idx + colspan, len(cell_occupancy[0]))):
                        if r != row_idx or c != col_idx:  # 不标记起始单元格
                            if r < len(cell_occupancy) and c < len(cell_occupancy[r]):
                                cell_occupancy[r][c] = True
        
        # 添加内容到单元格
        para = cell.paragraphs[0]  # 使用第一个段落
        HtmlToWordConverter._process_inline_content(doc, element, para, default_font, default_font_size)
        
        # 设置单元格样式
        styles = HtmlToWordConverter._parse_css_styles(element.get('style', ''))
        if 'text-align' in styles:
            alignment_map = {
                'left': WD_ALIGN_PARAGRAPH.LEFT,
                'center': WD_ALIGN_PARAGRAPH.CENTER,
                'right': WD_ALIGN_PARAGRAPH.RIGHT
            }
            if styles['text-align'] in alignment_map:
                para.alignment = alignment_map[styles['text-align']]

    @staticmethod
    def _handle_inline(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context=None):
        """处理内联元素（加粗、斜体、span等）"""
        if parent_paragraph is None:
            # 如果没有父段落，则不应在此处创建新段落
            # 因为我们是在递归处理内联内容时调用此函数
            return

        # 创建Run并应用样式
        run = parent_paragraph.add_run(element.get_text(strip=True))
        run.font.name = default_font
        run.font.size = default_font_size

        # 根据标签类型应用样式
        if element.name in ['strong', 'b']:
            run.bold = True
        elif element.name in ['em', 'i']:
            run.italic = True
        elif element.name == 'u':
            run.underline = True
        elif element.name == 'span':
            styles = HtmlToWordConverter._parse_css_styles(element.get('style', ''))
            HtmlToWordConverter._apply_styles_to_run(run, styles)

    @staticmethod
    def _handle_break(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context=None):
        """处理换行"""
        if parent_paragraph:
            parent_paragraph.add_run().add_break()
        else:
            # 如果没有父段落，创建一个新的段落
            para = doc.add_paragraph()
            para.add_run().add_break()

    @staticmethod
    def _handle_unknown(doc, element: Tag, default_font: str = "宋体", default_font_size: Pt = Pt(12), parent_paragraph=None, context=None):
        """处理未知元素（默认作为段落处理）"""
        if element.get_text(strip=True):
            para = doc.add_paragraph()
            HtmlToWordConverter._process_inline_content(doc, element, para, default_font, default_font_size)

    @staticmethod
    def _process_inline_content(doc, element: Tag, paragraph, default_font: str = "宋体", default_font_size: Pt = Pt(12)):
        """处理元素内的内联内容"""
        for content in element.children:
            if isinstance(content, Tag):
                # 对于内联元素，传递当前段落
                if content.name in ['strong', 'b', 'span', 'em', 'i', 'u']:
                    HtmlToWordConverter._process_element(doc, content, default_font, default_font_size, paragraph)
                else:
                    # 对于其他元素，正常处理
                    HtmlToWordConverter._process_element(doc, content, default_font, default_font_size, paragraph)
            else:
                # 处理文本节点
                if hasattr(content, 'string') and content.string and content.string.strip():
                    # 添加纯文本
                    run = paragraph.add_run(content.string)
                    run.font.name = default_font
                    run.font.size = default_font_size
                    # 存储默认字体以便后续使用
                    run._default_font = default_font

    @staticmethod
    def _parse_css_styles(css_string: str) -> Dict[str, str]:
        """解析CSS样式字符串"""
        styles = {}
        if not css_string:
            return styles

        # 简单的CSS解析
        declarations = css_string.split(';')
        for declaration in declarations:
            if ':' in declaration:
                prop, value = declaration.split(':', 1)
                styles[prop.strip()] = value.strip()

        return styles

    @staticmethod
    def _apply_styles_to_run(run, styles: Dict[str, str]):
        """将CSS样式应用到Run"""
        # 确保始终使用默认字体
        if hasattr(run, '_default_font'):
            run.font.name = run._default_font
        
        for css_prop, css_value in styles.items():
            if css_prop == 'color':
                # 处理颜色
                color = HtmlToWordConverter._parse_color(css_value)
                if color:
                    run.font.color.rgb = color
            elif css_prop == 'font-weight':
                if css_value == 'bold' or css_value.isdigit() and int(css_value) >= 700:
                    run.bold = True
            elif css_prop == 'font-style' and css_value == 'italic':
                run.italic = True
            elif css_prop == 'text-decoration':
                if css_value == 'underline':
                    run.underline = True
                elif css_value == 'line-through':
                    run.font.strike = True
            elif css_prop == 'font-family':
                # 忽略CSS中的字体设置，始终使用默认字体
                pass

    @staticmethod
    def _apply_styles_to_paragraph(paragraph, styles: Dict[str, str]):
        """将CSS样式应用到段落"""
        for css_prop, css_value in styles.items():
            if css_prop == 'text-align':
                alignment_map = {
                    'left': WD_ALIGN_PARAGRAPH.LEFT,
                    'center': WD_ALIGN_PARAGRAPH.CENTER,
                    'right': WD_ALIGN_PARAGRAPH.RIGHT,
                    'justify': WD_ALIGN_PARAGRAPH.JUSTIFY
                }
                if css_value in alignment_map:
                    paragraph.alignment = alignment_map[css_value]
            elif css_prop == 'line-height':
                try:
                    line_height = float(css_value)
                    paragraph.paragraph_format.line_height = line_height
                except ValueError:
                    pass

    @staticmethod
    def _parse_color(color_value: str) -> Optional[RGBColor]:
        """解析颜色值"""
        color_value = color_value.strip().lower()
        
        # 常见颜色名称映射
        color_names = {
            'black': '#000000',
            'white': '#ffffff',
            'red': '#ff0000',
            'green': '#008000',
            'blue': '#0000ff',
            'yellow': '#ffff00',
            'orange': '#ffa500',
            'purple': '#800080',
            'gray': '#808080',
            'grey': '#808080',
            'brown': '#a52a2a',
            'pink': '#ffc0cb',
            'cyan': '#00ffff',
            'magenta': '#ff00ff',
        }
        
        # 如果是颜色名称，转换为十六进制
        if color_value in color_names:
            color_value = color_names[color_value]

        # 十六进制颜色
        if color_value.startswith('#'):
            hex_color = color_value.lstrip('#')
            if len(hex_color) == 6:
                try:
                    r = int(hex_color[0:2], 16)
                    g = int(hex_color[2:4], 16)
                    b = int(hex_color[4:6], 16)
                    return RGBColor(r, g, b)
                except ValueError:
                    pass

        # RGB颜色
        rgb_match = re.match(r'rgb\((\d+),\s*(\d+),\s*(\d+)\)', color_value)
        if rgb_match:
            try:
                r = int(rgb_match.group(1))
                g = int(rgb_match.group(2))
                b = int(rgb_match.group(3))
                return RGBColor(r, g, b)
            except ValueError:
                pass

        # RGBA颜色 (忽略alpha通道)
        rgba_match = re.match(r'rgba\((\d+),\s*(\d+),\s*(\d+),\s*[\d.]+\)', color_value)
        if rgba_match:
            try:
                r = int(rgba_match.group(1))
                g = int(rgba_match.group(2))
                b = int(rgba_match.group(3))
                return RGBColor(r, g, b)
            except ValueError:
                pass

        return None

    @staticmethod
    def _calculate_column_count(rows):
        """计算表格的实际列数（考虑colspan）"""
        max_cols = 0
        for row in rows:
            cols = 0
            cells = row.find_all(['td', 'th'])
            for cell in cells:
                colspan = int(cell.get('colspan', '1'))
                cols += colspan
            max_cols = max(max_cols, cols)
        return max_cols