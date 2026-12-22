from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_examples_in_ui():
    app = AppTest.from_file(str(Path(__file__).parents[1] / "app.py"), default_timeout=60).run()
    app.button[0].click().run()
    assert app.warning
    assert app.selectbox[0].options == [
        "Custom text",
        "Fully supported | Order delivery policy",
        "Completely unsupported | Product warranty policy",
        "Partially supported | Refund policy",
        "Missing required facts | Product replacement policy",
    ]
    for index, expected in enumerate(["100%", "0%", "33.33%"], 1):
        app.selectbox[0].select_index(index).run()
        app.button[0].click().run()
        assert not app.exception
        assert app.metric[0].value == expected
        assert len(app.text) == 9
        if index == 1:
            assert all("₹999" in field.value for field in app.text_area)
            assert "₹999" in app.text[1].value
    assert [m.value for m in app.metric[1:]] == ["1", "1", "1"]
    assert app.text[-2].value == "Refund processing takes 7 business days."
    assert app.subheader[0].value == "Missing Required Facts"
    assert not app.warning
    app.selectbox[0].select_index(4).run()
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[0].value == "100%"
    assert app.warning[0].value == "Potentially missing required facts: 2"
    assert [m.value for m in app.metric[1:]] == ["1", "0", "0"]
    assert app.text[0].value == "Customers must provide photographs of the damaged product."
    assert app.text[1].value == "The original invoice is required."
