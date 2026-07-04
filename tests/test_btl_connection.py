import pytest
from agent.btl_client import chat, BTLClientError


def test_btl_hello():
    response = chat(
        messages=[{"role": "user", "content": "Say 'hello' in one word."}],
        system="You are a helpful assistant. Reply in one word only.",
    )
    assert isinstance(response, str), f"Expected string, got {type(response)}"
    assert len(response.strip()) > 0, "Response was empty"
    print(f"\nModel response: {response}")


def test_btl_missing_key():
    import importlib
    import agent.config
    import agent.btl_client
    original = agent.config.BTL_API_KEY
    agent.config.BTL_API_KEY = None
    importlib.reload(agent.btl_client)
    try:
        with pytest.raises(Exception, match="BTL_API_KEY"):
            agent.btl_client.chat(messages=[{"role": "user", "content": "hi"}])
    finally:
        agent.config.BTL_API_KEY = original
        importlib.reload(agent.btl_client)
