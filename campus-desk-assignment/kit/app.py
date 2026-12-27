import streamlit as st
from rag import Index, LLM, REFUSAL

st.set_page_config(page_title="Campus Desk | On-device assistant", page_icon="🎓", layout="centered")
st.title("Campus Desk")
st.caption(f"Ask about the B.Tech AI & DS regulations. Runs on this laptop with {LLM}. "
           "Your questions never leave the machine.")

with st.sidebar:
    method = st.radio("Retrieval method", ["hybrid", "bm25"],
                      help="bm25 = keyword search. hybrid = keyword + meaning.")


@st.cache_resource(show_spinner="Reading the document…")
def get_index(m):
    return Index(m)


question = st.chat_input("e.g. What is the minimum attendance required?")
if question:
    st.chat_message("user").write(question)
    try:
        with st.spinner("Thinking on device…"):
            result = get_index(method).answer(question)
    except Exception as e:
        st.error(f"{e}\n\nCheck that Ollama is running and both models are pulled.")
        st.stop()
    with st.chat_message("assistant"):
        if REFUSAL in result["answer"]:
            st.warning("I could not find this in the document.")
            label = "Passages searched"
        else:
            st.write(result["answer"])
            label = "Passages used"
        st.caption(f"{result['seconds']:.1f} s · fully local")
        st.markdown(f"**{label}**")
        for p in result["passages"]:
            with st.expander(f"Page {p['page']}"):
                st.write(p["text"])
else:
    st.info("Type a question below. Every answer shows the page and passage behind it.")
