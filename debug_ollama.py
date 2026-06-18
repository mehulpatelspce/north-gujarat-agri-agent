from agri_agent.agent import LocalAgriAgent

if __name__ == '__main__':
    agent = LocalAgriAgent(
        knowledge_path='data/local_knowledge.json',
        model_path='ayansh03/agribotv2:latest',
        backend='ollama',
    )
    print('AGENT CREATED')
    response = agent.answer_question('What is best for cotton in North Gujarat?')
    print('RESPONSE:', repr(response))
