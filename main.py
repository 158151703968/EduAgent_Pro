import gradio as gr
import time

# ==========================================
# 底层 LLM 调用接口 (目前为 Mock，方便你演示)
# ==========================================
def call_llm(system_prompt: str, user_input: str) -> str:
    """
    这是一个模拟的大模型调用函数。
    当你拿到真实的 API Key（如 OpenAI、DeepSeek、MiniMax 等），
    只需要在这里替换为真实的 API 请求代码即可。
    """
    time.sleep(1.5)  # 模拟大模型思考的延迟

    # 根据不同的 Agent 角色，返回不同的模拟结果（针对化学默认题目的硬编码演示）
    if "解析 Agent" in system_prompt:
        return "【解析完毕】\n提取核心考点：分子空间构型与中心原子杂化方式。\n诊断用户错误：用户将 $NH_3$ 误判为 sp2 杂化及平面三角形，忽略了 N 原子上的孤电子对对空间构型的影响。"
    elif "知识图谱 Agent" in system_prompt:
        return "【推理链路】\n1. 知识点映射：VSEPR（价层电子对互斥理论）与杂化轨道理论。\n2. 事实核查：N 原子最外层有 5 个电子，形成 3 个 N-H $\sigma$ 键，剩余 2 个电子组成 1 对孤电子对。\n3. 价层电子对数计算：3 (成键) + 1 (孤对) = 4。\n4. 结论推导：价层电子对数为 4，故中心原子采取 sp3 杂化。因存在一对孤对电子的排斥作用，分子构型被挤压为三角锥形，而非正四面体或平面三角形。"
    elif "导师 Agent" in system_prompt:
        return "【名师指导】\n你的主要问题在于忘记计算'孤电子对'啦！计算中心原子杂化类型时，一定不要漏掉未成键的电子对。\n\n【变式训练】\n题目：请根据 VSEPR 理论，推断 $H_2O$ (水) 分子中氧原子的杂化方式及其空间构型，并说明为什么它的键角比 $NH_3$ 还要小？"
    else:
        return "收到你的请求，正在处理..."


# ==========================================
# 定义多 Agent 系统
# ==========================================
class Agent:
    def __init__(self, name: str, role_prompt: str):
        self.name = name
        self.role_prompt = role_prompt

    def run(self, context: str) -> str:
        return call_llm(self.role_prompt, context)


class EduAgentSystem:
    def __init__(self):
        # 1. 初始化解析 Agent
        self.parser_agent = Agent(
            name="解析 Agent",
            role_prompt="你是解析 Agent。你的任务是提取学生输入的错题考点，并分析学生错误答案的逻辑漏洞。"
        )
        # 2. 初始化知识图谱 Agent
        self.kg_agent = Agent(
            name="知识图谱 Agent",
            role_prompt="你是知识图谱 Agent。你需要根据提取的考点，进行长链推理，一步步推导出正确的化学原理和解题步骤。"
        )
        # 3. 初始化导师 Agent
        self.tutor_agent = Agent(
            name="导师 Agent",
            role_prompt="你是导师 Agent。结合前面的分析，用亲切的语气给学生纠错，并生成一道相关的变式训练题。"
        )

    def process(self, question: str, wrong_answer: str):
        context = f"题目：{question}\n学生答案：{wrong_answer}"

        # Agent 1 工作
        yield "解析 Agent 正在拆解题目...", "", ""
        step1_result = self.parser_agent.run(context)

        # Agent 2 工作
        yield step1_result, "知识图谱 Agent 正在进行长链推理...", ""
        step2_result = self.kg_agent.run(step1_result)

        # Agent 3 工作
        yield step1_result, step2_result, "导师 Agent 正在为你定制变式训练..."
        step3_result = self.tutor_agent.run(f"{step1_result}\n{step2_result}")

        # 最终输出
        yield step1_result, step2_result, step3_result


# ==========================================
# 构建 Gradio 前端 UI
# ==========================================
agent_system = EduAgentSystem()

with gr.Blocks(title="教编备考 - 多 Agent 错题解析系统") as demo:
    gr.Markdown("## 🧪 教师编制备考：个性化错题解析与变式训练 Agent")
    gr.Markdown("本项目基于多 Agent 协作与长链推理构建。通过解析题干、知识图谱映射、名师变式生成，帮助考生精准攻克薄弱考点。")

    with gr.Row():
        with gr.Column(scale=1):
            question_input = gr.Textbox(
                label="请输入你的错题 (题干)",
                lines=3,
                value="写出 $NH_3$ 的中心原子杂化方式及空间构型。"
            )
            wrong_answer_input = gr.Textbox(
                label="请输入你的错误答案",
                lines=2,
                value="sp2杂化，平面三角形"
            )
            submit_btn = gr.Button("🚀 启动多 Agent 深度解析", variant="primary")

        with gr.Column(scale=2):
            gr.Markdown("### Agent 协作流")
            out_parser = gr.Textbox(label="Agent 1: 语义拆解与诊断", lines=3, interactive=False)
            out_kg = gr.Textbox(label="Agent 2: 知识图谱长链推理", lines=5, interactive=False)
            out_tutor = gr.Textbox(label="Agent 3: 导师点评与变式训练", lines=5, interactive=False)

    # 绑定事件
    submit_btn.click(
        fn=agent_system.process,
        inputs=[question_input, wrong_answer_input],
        outputs=[out_parser, out_kg, out_tutor]
    )

if __name__ == "__main__":
    # 启动应用
    demo.launch(server_name="127.0.0.1", server_port=7860, inbrowser=True, theme=gr.themes.Soft())
