import json
import os
from datetime import datetime
from pathlib import Path

import streamlit as st

from chat import now_iso, run_model_tool_loop, safe_slug, write_transcript
from env_loader import load_lab_env
from providers import make_provider
from tools import load_tool_declarations, to_openai_tools
from versioning import artifact_version_dict, build_artifact_version

ROOT = Path(__file__).parent
ARTIFACTS_DIR = ROOT / "artifacts"
TRANSCRIPTS_DIR = ROOT / "transcripts"
load_lab_env(ROOT)

st.set_page_config(page_title="Agent Interface", layout="wide")
st.title("Interactive Agent Test App")

tab_run, tab_history = st.tabs(["Run Scenario", "View Transcripts"])

with tab_run:
    st.header("Test a Scenario")
    col1, col2, col3 = st.columns(3)
    with col1:
        provider_name = st.selectbox("Provider", ["gemini", "openai", "anthropic", "openrouter"], index=3)
    with col2:
        model_name = st.text_input("Model (optional)", value="")
    with col3:
        version_name = st.text_input("Version Label", value="v0")

    scenario = st.text_area("Request / Scenario", height=150)
    
    if st.button("Run Agent", type="primary"):
        if not scenario.strip():
            st.warning("Please enter a request.")
        else:
            with st.spinner("Running agent..."):
                try:
                    # Load artifacts
                    system_prompt = (ARTIFACTS_DIR / "system_prompt.md").read_text(encoding="utf-8")
                    tool_declarations = load_tool_declarations(ARTIFACTS_DIR / "tools.yaml")
                    openai_tools = to_openai_tools(tool_declarations)
                    
                    provider = make_provider(provider_name)
                    selected_model = model_name if model_name else getattr(provider, "default_model", None)
                    artifact_version = build_artifact_version(version_name, ARTIFACTS_DIR / "system_prompt.md", ARTIFACTS_DIR / "tools.yaml")
                    
                    messages = [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": scenario}
                    ]
                    
                    # Call the existing loop
                    result = run_model_tool_loop(
                        provider=provider,
                        messages=messages,
                        tools=openai_tools,
                        model=selected_model,
                        max_tool_rounds=5
                    )
                    
                    # Prepare transcript data
                    timestamp = datetime.now().strftime("%Y%m%dT%H%M%S%f")
                    transcript_id = "_".join([
                        safe_slug(version_name),
                        safe_slug(provider_name),
                        timestamp,
                    ])
                    transcript_path = TRANSCRIPTS_DIR / f"{transcript_id}.transcript.json"
                    
                    turn_record = {
                        "turn_index": 1,
                        "started_at": now_iso(),
                        "user": scenario,
                        "status": result.get("status"),
                        "assistant_text": result.get("assistant_text"),
                        "rounds": result.get("rounds", []),
                        "tool_events": result.get("tool_events", []),
                        "ended_at": now_iso()
                    }
                    
                    transcript = {
                        "transcript_id": transcript_id,
                        **artifact_version_dict(artifact_version),
                        "provider": provider_name,
                        "model": selected_model,
                        "system_prompt": system_prompt,
                        "tools": str(ARTIFACTS_DIR / "tools.yaml"),
                        "history_window": 0,
                        "max_tool_rounds": 5,
                        "created_at": now_iso(),
                        "updated_at": now_iso(),
                        "turns": [turn_record]
                    }
                    
                    write_transcript(transcript_path, transcript)
                    st.success(f"Run completed and saved to {transcript_path.name}!")
                    
                    # Display Current Run
                    st.subheader("Request")
                    st.info(scenario)
                    
                    st.subheader("Final Response")
                    st.success(result.get("assistant_text", ""))
                    
                    st.subheader("Artifact Version")
                    st.json(artifact_version_dict(artifact_version))
                    
                    st.subheader("Rounds")
                    for i, r in enumerate(result.get("rounds", [])):
                        with st.expander(f"Round {i+1}", expanded=True):
                            if r.get("assistant_text"):
                                st.write("**Assistant Thinking / Output:**")
                                st.write(r.get("assistant_text"))
                            
                            tool_calls = r.get("tool_calls", [])
                            if tool_calls:
                                st.write("**Tool Calls:**")
                                for tc in tool_calls:
                                    st.code(f"{tc.get('name')}({json.dumps(tc.get('args'), ensure_ascii=False)})")
                                
                            tool_results = r.get("tool_results", [])
                            if tool_results:
                                st.write("**Tool Results:**")
                                for tr in tool_results:
                                    res = tr.get("result", {})
                                    if isinstance(res, dict) and "error" in res:
                                        st.error(f"{tr.get('tool')}: {res.get('error')} - {res.get('message')}")
                                    else:
                                        st.json(res)
                except Exception as e:
                    st.error(f"Error during run: {str(e)}")

with tab_history:
    st.header("Transcript History")
    if TRANSCRIPTS_DIR.exists():
        files = list(TRANSCRIPTS_DIR.glob("*.json"))
        files.sort(key=os.path.getmtime, reverse=True)
        
        if not files:
            st.info("No transcripts found.")
        else:
            selected_file = st.selectbox("Select a transcript to view", files, format_func=lambda x: f"{x.name} ({datetime.fromtimestamp(x.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')})")
            
            if selected_file:
                try:
                    with open(selected_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        
                    st.subheader("Metadata")
                    col_m1, col_m2 = st.columns(2)
                    with col_m1:
                        st.write(f"**Version:** {data.get('version')}")
                        st.write(f"**Provider:** {data.get('provider')}")
                        st.write(f"**Model:** {data.get('model')}")
                    with col_m2:
                        st.write(f"**Created At:** {data.get('created_at')}")
                        st.write(f"**Artifact Version:** {data.get('artifact_version')}")
                        
                    st.divider()
                    
                    for turn in data.get("turns", []):
                        st.subheader("Request")
                        st.info(turn.get("user"))
                        
                        st.subheader("Final Response")
                        if turn.get("status") == "provider_error":
                            st.error(turn.get("error"))
                        else:
                            st.success(turn.get("assistant_text", ""))
                        
                        st.subheader("Rounds Details")
                        for i, r in enumerate(turn.get("rounds", [])):
                            with st.expander(f"Round {i+1}"):
                                if r.get("assistant_text"):
                                    st.write("**Assistant Text:**", r.get("assistant_text"))
                                
                                tool_calls = r.get("tool_calls", [])
                                if tool_calls:
                                    st.write("**Tool Calls:**")
                                    for tc in tool_calls:
                                        st.code(f"{tc.get('name')}({json.dumps(tc.get('args'), ensure_ascii=False)})")
                                
                                tool_results = r.get("tool_results", [])
                                if tool_results:
                                    st.write("**Tool Results:**")
                                    for tr in tool_results:
                                        res = tr.get("result", {})
                                        if isinstance(res, dict) and "error" in res:
                                            st.error(f"{tr.get('tool')}: {res.get('error')} - {res.get('message')}")
                                        else:
                                            st.json(res)
                except Exception as e:
                    st.error(f"Failed to read transcript: {str(e)}")
    else:
        st.info("No transcripts directory exists yet.")
