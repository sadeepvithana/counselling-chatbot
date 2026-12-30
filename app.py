import streamlit as st, bot
st.title("Undergraduate Counselling Support Chatbot")
st.caption("Preliminary information only, not diagnosis or therapy. Do not enter identifying details.")
onto = st.sidebar.toggle("Use ontology", True)
if q := st.chat_input("Ask a question"):
    st.chat_message("user").write(q)
    r = bot.answer(q, onto)
    with st.chat_message("assistant"):
        st.write(r["answer"])
        st.caption(f"Status: {r['status']} | Concerns: {r['concepts']} | Referrals: {r['referrals']}")
        with st.expander("Retrieved evidence"):
            for s in r["sources"]:
                st.write(f"**{s['file']}: {s['title']}** (similarity {s['score']})")
                st.write(s["text"])
