import sys
sys.path.insert(0, 'src')
print('Importing agent...')
try:
    from agri_agent.agent import LocalAgriAgent
    print('Creating agent...')
    agent = LocalAgriAgent(
        'data/local_knowledge.json',
        model_path='Jayasimma/Puzhavan:latest',
        backend='ollama'
    )
    print('Asking question...')
    try:
        out = agent.answer_question('Best crop?')
        print('Got answer')
    except Exception as e:
        print('Exception in answer_question:', e)
        out = 'ERROR'
    print('OUTPUT_BEGIN')
    print(repr(out))
    print('OUTPUT_END')
    print('HAS_ESCAPE', '\x1b' in out)
except Exception as e:
    print('ERROR:', e)
    import traceback
    traceback.print_exc()
