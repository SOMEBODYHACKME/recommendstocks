"""
股票分析工具集
"""
import os
import pandas as pd
import json
import tushare as ts
from typing import List, Dict, Any
from langchain.tools import tool, ToolRuntime
from coze_coding_dev_sdk import SearchClient, DocumentGenerationClient, PDFConfig, XLSXConfig
from coze_coding_utils.runtime_ctx.context import new_context

# 设置Tushare Token（仅从环境变量读取，请勿硬编码）
TUSHARE_TOKEN = os.getenv("TUSHARE_TOKEN")
if TUSHARE_TOKEN:
    ts.set_token(TUSHARE_TOKEN)


@tool
def read_stock_list(file_path: str, sheet_name: str = "") -> str:
    """
    读取Excel文件中的股票列表
    
    Args:
        file_path: Excel文件路径（相对于项目根目录）
        sheet_name: 工作表名称，如果不指定则自动读取第一个工作表
    
    Returns:
        返回股票列表的JSON字符串，包含股票代码和名称等信息
    """
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    full_path = os.path.join(workspace_path, file_path)
    
    if not os.path.exists(full_path):
        return f"错误：文件不存在 - {full_path}"
    
    try:
        # 如果没有指定sheet_name，读取第一个工作表
        if not sheet_name:
            df = pd.read_excel(full_path, dtype={'股票代码': str})
        else:
            df = pd.read_excel(full_path, sheet_name=sheet_name, dtype={'股票代码': str})
        
        # 确保股票代码保持6位格式（补齐前导0）
        if '股票代码' in df.columns:
            df['股票代码'] = df['股票代码'].apply(lambda x: str(x).zfill(6) if pd.notna(x) else x)
        
        # 将DataFrame转换为JSON格式
        result = df.to_json(orient='records', force_ascii=False)
        return f"成功读取 {len(df)} 支股票：\n{result}"
    except Exception as e:
        return f"读取文件失败：{str(e)}"


@tool
def search_stock_info(stock_code: str, stock_name: str = "", runtime: ToolRuntime = None) -> str:
    """
    搜索股票的实时信息、价格、基本面数据和技术分析
    
    Args:
        stock_code: 股票代码（如：000001, 600519）
        stock_name: 股票名称（可选，用于更精确搜索）
    
    Returns:
        返回股票的综合信息，包括价格、基本面、技术面等
    """
    ctx = runtime.context if runtime else new_context(method="search.stock")
    client = SearchClient(ctx=ctx)
    
    # 构建搜索查询
    query_parts = [stock_code]
    if stock_name:
        query_parts.append(stock_name)
    
    # 添加关键词以获取更全面的信息
    query = " ".join(query_parts) + " 股票 最新价格 基本面 财务数据 技术分析"
    
    try:
        response = client.web_search_with_summary(
            query=query,
            count=10
        )
        
        results = []
        if response.summary:
            results.append(f"AI摘要：\n{response.summary}\n")
        
        if response.web_items:
            results.append("详细信息来源：")
            for i, item in enumerate(response.web_items, 1):
                results.append(f"{i}. {item.title}")
                results.append(f"   来源：{item.site_name}")
                results.append(f"   链接：{item.url}")
                if item.snippet:
                    results.append(f"   摘要：{item.snippet[:200]}...")
                results.append("")
        
        return "\n".join(results) if results else "未找到相关信息"
    except Exception as e:
        return f"搜索股票信息失败：{str(e)}"


@tool
def search_macro_info(topic: str = "最新", runtime: ToolRuntime = None) -> str:
    """
    搜索宏观政策、国际局势和经济指标
    
    Args:
        topic: 搜索主题，如"最新"、"货币政策"、"财政政策"等，默认为"最新"
    
    Returns:
        返回宏观经济政策和国际局势的综合信息
    """
    ctx = runtime.context if runtime else new_context(method="search.macro")
    client = SearchClient(ctx=ctx)
    
    query = f"{topic} 中国宏观政策 央行政策 经济数据 国际局势"
    
    try:
        response = client.web_search_with_summary(
            query=query,
            count=10
        )
        
        results = []
        if response.summary:
            results.append(f"AI摘要：\n{response.summary}\n")
        
        if response.web_items:
            results.append("详细信息来源：")
            for i, item in enumerate(response.web_items, 1):
                results.append(f"{i}. {item.title}")
                results.append(f"   来源：{item.site_name}")
                results.append(f"   链接：{item.url}")
                if item.snippet:
                    results.append(f"   摘要：{item.snippet[:200]}...")
                results.append("")
        
        return "\n".join(results) if results else "未找到相关信息"
    except Exception as e:
        return f"搜索宏观信息失败：{str(e)}"


@tool
def search_industry_info(industry: str, runtime: ToolRuntime = None) -> str:
    """
    搜索特定行业的最新动态、政策影响和市场趋势
    
    Args:
        industry: 行业名称，如"新能源汽车"、"半导体"、"医药"等
    
    Returns:
        返回行业动态的综合信息
    """
    ctx = runtime.context if runtime else new_context(method="search.industry")
    client = SearchClient(ctx=ctx)
    
    query = f"{industry} 行业 最新动态 政策影响 市场趋势 发展前景"
    
    try:
        response = client.web_search_with_summary(
            query=query,
            count=10
        )
        
        results = []
        if response.summary:
            results.append(f"AI摘要：\n{response.summary}\n")
        
        if response.web_items:
            results.append("详细信息来源：")
            for i, item in enumerate(response.web_items, 1):
                results.append(f"{i}. {item.title}")
                results.append(f"   来源：{item.site_name}")
                results.append(f"   链接：{item.url}")
                if item.snippet:
                    results.append(f"   摘要：{item.snippet[:200]}...")
                results.append("")
        
        return "\n".join(results) if results else "未找到相关信息"
    except Exception as e:
        return f"搜索行业信息失败：{str(e)}"


@tool
def batch_collect_all_info(
    stock_list_json: str, 
    industries: List[str], 
    runtime: ToolRuntime = None
) -> str:
    """
    批量搜集所有股票信息、宏观政策和行业动态
    
    Args:
        stock_list_json: 股票列表的JSON字符串，格式为[{"股票代码":"000001","股票名称":"平安银行","所属行业":"银行"},...]
        industries: 需要搜集的行业列表，如["银行","食品饮料","汽车"]
    
    Returns:
        返回所有搜集到的信息，按类别组织
    """
    try:
        import re
        
        # 清理和预处理JSON字符串
        cleaned_json = stock_list_json.strip()
        
        # 移除控制字符
        cleaned_json = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', cleaned_json)
        
        # 尝试解析JSON数据
        stocks = None
        try:
            stocks = json.loads(cleaned_json)
        except json.JSONDecodeError as e:
            # 如果解析失败，尝试修复常见问题
            try:
                # 尝试修复：可能字符串被截断，尝试补全
                if not cleaned_json.endswith(']'):
                    # 尝试找到最后一个完整的对象
                    last_complete = cleaned_json.rfind('},')
                    if last_complete > 0:
                        cleaned_json_fixed = cleaned_json[:last_complete+1] + ']'
                        stocks = json.loads(cleaned_json_fixed)
                elif not cleaned_json.endswith('"}'):
                    # 尝试找到最后一个完整的对象
                    last_complete = cleaned_json.rfind('},')
                    if last_complete > 0:
                        cleaned_json_fixed = cleaned_json[:last_complete+1] + ']'
                        stocks = json.loads(cleaned_json_fixed)
            except Exception:
                pass
            
            # 如果仍然失败，返回详细错误信息
            if stocks is None:
                error_pos = e.pos if hasattr(e, 'pos') else 0
                error_context = cleaned_json[max(0, error_pos-100):error_pos+100]
                # 显示完整JSON的前500和后500字符，帮助诊断
                json_preview_start = cleaned_json[:500]
                json_preview_end = cleaned_json[-500:] if len(cleaned_json) > 500 else ""
                return (
                    f"❌ JSON解析失败\n\n"
                    f"错误：{str(e)}\n\n"
                    f"错误位置：第{e.lineno}行，第{e.colno}列\n\n"
                    f"错误位置附近内容：\n...{error_context}...\n\n"
                    f"JSON开头（前500字符）：\n{json_preview_start}\n\n"
                    f"JSON结尾（后500字符）：\n{json_preview_end}\n\n"
                    f"JSON总长度：{len(cleaned_json)}字符\n\n"
                    f"请检查stock_list_json参数是否完整。"
                )
        
        ctx = runtime.context if runtime else new_context(method="batch.collect")
        client = SearchClient(ctx=ctx)
        
        results = {
            "宏观政策": "",
            "行业动态": {},
            "股票信息": {}
        }
        
        # 1. 搜集宏观政策信息（极简版）
        macro_query = "最新 中国宏观政策 经济数据"
        try:
            macro_response = client.web_search_with_summary(
                query=macro_query,
                count=3  # 减少到3条
            )
            if macro_response.summary:
                # 截取前200字
                summary = macro_response.summary[:200]
                results["宏观政策"] = f"AI摘要：\n{summary}\n"
            if macro_response.web_items:
                results["宏观政策"] += "主要来源：\n"
                for i, item in enumerate(macro_response.web_items[:2], 1):  # 只显示2条
                    results["宏观政策"] += f"{i}. {item.title}\n"
        except Exception as e:
            results["宏观政策"] = f"搜集宏观信息失败：{str(e)}"
        
        # 2. 搜集行业动态信息（极简版，去重）
        unique_industries = list(set(industries))
        for industry in unique_industries:
            query = f"{industry} 行业 最新动态"
            try:
                response = client.web_search_with_summary(query=query, count=2)  # 减少到2条
                industry_result = ""
                if response.summary:
                    # 截取前150字
                    industry_result = f"AI摘要：{response.summary[:150]}\n"
                if response.web_items:
                    industry_result += f"资讯：{response.web_items[0].title}\n"  # 只显示1条
                results["行业动态"][industry] = industry_result if industry_result else "暂无信息"
            except Exception as e:
                results["行业动态"][industry] = f"搜索失败：{str(e)}"
        
        # 3. 股票信息已在get_realtime_stock_data中获取，无需重复搜索
        # 直接返回格式化的结果
        output = "=== 批量信息搜集完成 ===\n\n"
        
        output += "【1. 宏观政策】\n"
        output += results["宏观政策"] + "\n"
        
        output += "【2. 行业动态】\n"
        for industry, info in results["行业动态"].items():
            output += f"\n▶ {industry}行业：\n{info}\n"
        
        output += "\n提示：股票实时数据已通过get_realtime_stock_data获取，无需重复搜索。"
        
        return output
        
    except Exception as e:
        return f"批量搜集信息失败：{str(e)}"


@tool
def get_realtime_stock_data(stock_codes: List[str]) -> str:
    """
    获取股票的实时行情数据（当日真实数据），使用Tushare API
    
    Args:
        stock_codes: 股票代码列表，如 ["000001", "600519", "000333"]
    
    Returns:
        返回所有股票的实时行情数据，包括：代码、名称、价格、涨跌幅、成交量等
    """
    try:
        # 使用旧版免费接口获取实时数据
        df = ts.get_realtime_quotes(stock_codes)
        
        if df.empty:
            return "未获取到任何股票数据，请检查股票代码是否正确"
        
        results = []
        
        # 直接转换为字典列表，避免类型检查问题
        for idx in range(len(df)):
            row_dict = df.iloc[idx].to_dict()
            
            code = str(row_dict.get('code', ''))
            name = str(row_dict.get('name', ''))
            
            # 获取数据值
            price_str = str(row_dict.get('price', '0'))
            pre_close_str = str(row_dict.get('pre_close', '0'))
            open_str = str(row_dict.get('open', '0'))
            high_str = str(row_dict.get('high', '0'))
            low_str = str(row_dict.get('low', '0'))
            volume_str = str(row_dict.get('volume', '0'))
            amount_str = str(row_dict.get('amount', '0'))
            
            # 转换为数字
            try:
                price = float(price_str) if price_str.strip() and price_str.strip() != '' else 0
            except:
                price = 0
            
            try:
                pre_close = float(pre_close_str) if pre_close_str.strip() and pre_close_str.strip() != '' else 0
            except:
                pre_close = 0
            
            try:
                open_price = float(open_str) if open_str.strip() and open_str.strip() != '' else 0
            except:
                open_price = 0
            
            try:
                high = float(high_str) if high_str.strip() and high_str.strip() != '' else 0
            except:
                high = 0
            
            try:
                low = float(low_str) if low_str.strip() and low_str.strip() != '' else 0
            except:
                low = 0
            
            try:
                volume = float(volume_str) if volume_str.strip() and volume_str.strip() != '' else 0
            except:
                volume = 0
            
            try:
                amount = float(amount_str) if amount_str.strip() and amount_str.strip() != '' else 0
            except:
                amount = 0
            
            # 计算涨跌幅
            change = price - pre_close
            change_pct = (change / pre_close) * 100 if pre_close != 0 else 0
            
            results.append({
                "股票代码": code,
                "股票名称": name,
                "最新价": f"{price:.2f}" if price > 0 else "N/A",
                "昨收": f"{pre_close:.2f}" if pre_close > 0 else "N/A",
                "开盘价": f"{open_price:.2f}" if open_price > 0 else "N/A",
                "最高价": f"{high:.2f}" if high > 0 else "N/A",
                "最低价": f"{low:.2f}" if low > 0 else "N/A",
                "涨跌额": f"{change:.2f}" if price > 0 else "N/A",
                "涨跌幅": f"{change_pct:.2f}%" if pre_close > 0 else "N/A",
                "成交量": f"{volume:.0f}" if volume > 0 else "N/A",
                "成交额": f"{amount:.2f}" if amount > 0 else "N/A",
                "日期": str(row_dict.get('date', '')) if 'date' in row_dict else "",
                "时间": str(row_dict.get('time', '')) if 'time' in row_dict else "",
                "状态": "正常"
            })
        
        # 格式化输出
        output = f"=== 实时股票数据（共获取{len(results)}支股票，数据源：Tushare）===\n\n"
        
        for stock in results:
            if "最新价" in stock:
                output += f"【{stock['股票名称']}（{stock['股票代码']}）】\n"
                output += f"  最新价：{stock['最新价']}  涨跌幅：{stock['涨跌幅']}  涨跌额：{stock['涨跌额']}\n"
                output += f"  开盘价：{stock['开盘价']}  最高价：{stock['最高价']}  最低价：{stock['最低价']}  昨收：{stock['昨收']}\n"
                output += f"  成交量：{stock['成交量']}  成交额：{stock['成交额']}\n"
                output += f"  更新时间：{stock['日期']} {stock['时间']}\n"
                output += f"  状态：{stock['状态']}\n\n"
            else:
                output += f"【{stock['股票名称']}（{stock['股票代码']}）】状态：{stock['状态']}\n\n"
        
        # 同时返回JSON格式供程序使用
        output += "\n" + "="*60 + "\n"
        output += "JSON格式数据：\n"
        output += json.dumps(results, ensure_ascii=False, indent=2)
        
        return output
        
    except Exception as e:
        return f"获取实时股票数据失败：{str(e)}"


@tool
def generate_pdf_report(report_content: str, title: str = "stock_analysis_report") -> str:
    """
    生成PDF格式的股票分析报告
    
    Args:
        report_content: Markdown格式的报告内容
        title: 报告标题（必须是英文，用于文件名生成），默认为"stock_analysis_report"
    
    Returns:
        返回PDF文件的下载链接（有效期24小时）
    """
    try:
        # 配置PDF生成参数
        pdf_config = PDFConfig(
            page_size="A4",
            left_margin=72,
            right_margin=72,
            top_margin=72,
            bottom_margin=18
        )
        
        # 初始化文档生成客户端
        client = DocumentGenerationClient(pdf_config=pdf_config)
        
        # 生成PDF
        download_url = client.create_pdf_from_markdown(
            markdown_content=report_content,
            title=title
        )
        
        return f"✅ PDF报告生成成功！\n\n下载链接（有效期24小时）：\n{download_url}"
        
    except Exception as e:
        return f"生成PDF报告失败：{str(e)}"


@tool
def generate_excel_report(stock_data_json: str, title: str = "stock_data_report") -> str:
    """
    生成Excel格式的股票数据报告
    
    Args:
        stock_data_json: 股票数据的JSON字符串，格式为：
            [
                {
                    "股票代码": "000001",
                    "股票名称": "平安银行",
                    "所属行业": "银行",
                    "最新价": "10.88",
                    "涨跌幅": "-0.73%",
                    "涨跌额": "-0.08",
                    "成交量": "62421195",
                    "成交额": "681086518.72",
                    "预测次日收益率": "+0.3%",
                    "推荐理由": "业绩稳健，适合低风险配置"
                },
                ...
            ]
        title: 报告标题（必须是英文，用于文件名生成），默认为"stock_data_report"
    
    Returns:
        返回Excel文件的下载链接（有效期24小时）
    """
    try:
        # 清理JSON字符串：移除可能导致解析失败的特殊字符
        cleaned_json = stock_data_json.strip()
        
        # 预处理：修复常见的JSON格式问题
        import re
        
        # 1. 移除控制字符（除了JSON格式必须的字符）
        # 移除所有控制字符（ASCII 0-31），除了允许的空白字符
        cleaned_json = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', cleaned_json)
        
        # 2. 修复未转义的换行符和制表符
        # 在字符串值内部，将未转义的换行符替换为空格
        def fix_unescaped_chars(match):
            # 这是一个简化的处理，实际应该更仔细地处理
            return match.group(0).replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
        
        # 3. 尝试修复引号问题
        # 检查是否有不匹配的引号
        open_quotes = cleaned_json.count('"')
        if open_quotes % 2 != 0:
            return f"JSON格式错误：引号数量不匹配（共{open_quotes}个引号，应为偶数）。请检查数据格式。"
        
        # 尝试解析JSON数据
        try:
            stock_data = json.loads(cleaned_json)
        except json.JSONDecodeError as e:
            # 如果解析失败，尝试更激进的修复方法
            error_pos = e.pos if hasattr(e, 'pos') else 0
            
            # 方法1: 尝试移除问题字符附近的内容
            try:
                # 查找问题位置所在的字符串
                start = cleaned_json.rfind('"', 0, error_pos)
                end = cleaned_json.find('"', error_pos)
                
                if start != -1 and end != -1:
                    # 提取问题字符串
                    problem_str = cleaned_json[start:end+1]
                    # 清理该字符串中的所有控制字符
                    clean_str = problem_str.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
                    clean_str = re.sub(r'[\x00-\x1f]', '', clean_str)
                    # 替换原字符串
                    cleaned_json = cleaned_json[:start] + clean_str + cleaned_json[end+1:]
                    
                    # 再次尝试解析
                    stock_data = json.loads(cleaned_json)
                else:
                    raise e
            except:
                # 方法2: 提供详细的错误信息
                error_context = cleaned_json[max(0, error_pos-80):error_pos+80]
                return (
                    f"❌ JSON数据解析失败\n\n"
                    f"错误类型：{str(e)}\n\n"
                    f"错误位置：第{e.lineno}行，第{e.colno}列\n\n"
                    f"错误位置附近内容：\n...{error_context}...\n\n"
                    f"🔧 解决方法：\n"
                    f"1. 推荐理由必须是单行文本，不能包含换行符\n"
                    f"2. 推荐理由中不要使用英文引号，请使用中文引号「」\n"
                    f"3. 推荐理由控制在30-50字以内\n"
                    f"4. 示例格式：业绩稳健，基本面良好，技术面支撑强\n\n"
                    f"请重新生成报告，确保JSON格式正确。"
                )
        if not isinstance(stock_data, list) or len(stock_data) == 0:
            return "错误：股票数据格式不正确，必须是包含股票信息的列表"
        
        # 清理每条股票数据中的特殊字符
        cleaned_data = []
        for idx, stock in enumerate(stock_data):
            cleaned_stock = {}
            for key, value in stock.items():
                if isinstance(value, str):
                    # 清理字符串值：移除或替换可能导致问题的字符
                    cleaned_value = value
                    
                    # 1. 移除所有控制字符（ASCII 0-31），除了空格
                    cleaned_value = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', cleaned_value)
                    
                    # 2. 替换换行符、制表符为空格
                    cleaned_value = cleaned_value.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
                    
                    # 3. 移除多余的空格
                    cleaned_value = ' '.join(cleaned_value.split())
                    
                    # 4. 对推荐理由进行特殊处理
                    if key == "推荐理由":
                        # 移除英文引号（保留中文引号）
                        cleaned_value = cleaned_value.replace('"', '「').replace('"', '」')
                        cleaned_value = cleaned_value.replace("'", '「').replace("'", '」')
                        # 限制长度（最多50个汉字，约75个字符）
                        if len(cleaned_value) > 75:
                            cleaned_value = cleaned_value[:72] + "..."
                    
                    cleaned_stock[key] = cleaned_value
                else:
                    cleaned_stock[key] = value
            cleaned_data.append(cleaned_stock)
        
        # 配置Excel生成参数
        xlsx_config = XLSXConfig(
            header_bg_color="4472C4",  # 蓝色表头
            auto_width=True
        )
        
        # 初始化文档生成客户端
        client = DocumentGenerationClient(xlsx_config=xlsx_config)
        
        # 生成Excel
        download_url = client.create_xlsx_from_list(
            data=cleaned_data,
            title=title,
            sheet_name="股票分析数据"
        )
        
        return f"✅ Excel报告生成成功！\n\n下载链接（有效期24小时）：\n{download_url}"
        
    except json.JSONDecodeError as e:
        return f"JSON数据解析失败：{str(e)}\n\n建议：请检查推荐理由字段是否包含特殊字符（如换行、引号等）。"
    except Exception as e:
        return f"生成Excel报告失败：{str(e)}"
