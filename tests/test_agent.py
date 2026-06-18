from agri_agent.agent import LocalAgriAgent


def test_load_knowledge_and_answer():
    agent = LocalAgriAgent(knowledge_path="data/local_knowledge.json")
    answer = agent.answer_question("What is the best irrigation advice for cotton in North Gujarat?")
    assert "North Gujarat" in answer or "cotton" in answer.lower()
