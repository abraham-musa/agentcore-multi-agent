# Adding a Specialist

Example: a **migration planner** that maps workloads to the 7 Rs.

1. **Optional tool** in `agents/tools.py`:
   ```python
   @tool
   def seven_rs() -> list[str]:
       """Return the AWS 7 Rs migration strategies."""
       return ["Retire", "Retain", "Rehost", "Relocate", "Replatform", "Repurchase", "Refactor"]
   ```
2. **Register** in `agents/team.py`:
   ```python
   Specialist(
       tool_name="ask_migration_planner",
       description="Ask the migration planner to assign a 7R strategy per workload.",
       system_prompt="You are an AWS migration strategist... Call seven_rs first...",
       tools=[seven_rs],
   ),
   ```
3. **Tell the supervisor** when to use it, in `SUPERVISOR_PROMPT`.
4. **Test:** `test_supervisor_exposes_each_specialist_as_tool` picks it up automatically. Add a unit test for the tool.
5. `agentcore launch` to redeploy.
