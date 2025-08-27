from agents import Agent, GuardrailFunctionOutput, Runner, output_guardrail
from pydantic import BaseModel


class SalaryGuardrailOutput(BaseModel):
    reason: str
    has_salary: bool


hide_salary_agent = Agent(
    name="hide-salary-agent",
    instructions="Hide the salary of the employee from the given input",
    model="gpt-4.1-mini",
    output_type=SalaryGuardrailOutput,
)


@output_guardrail
async def hide_salary_guardrail(ctx: str, agent: Agent, input: str):
    output = await Runner.run(hide_salary_agent, input)
    return GuardrailFunctionOutput(
        output_info=output.final_output.reason,
        tripwire_triggered=output.final_output.has_salary
    )
