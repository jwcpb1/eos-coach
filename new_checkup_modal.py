# Updated Organizational Checkup Modal Code
# This will be integrated into eos_coach.py

    # Organizational Checkup Modal
    if st.session_state.show_checkup_modal:
        st.markdown(
            """
            <style>
            .checkup-card {
                background: white;
                border-radius: 15px;
                padding: 30px;
                box-shadow: 0 8px 25px rgba(0,0,0,0.15);
                margin: 20px auto;
                max-width: 800px;
                transition: all 0.3s ease;
            }
            .progress-bar {
                background-color: #e0e0e0;
                border-radius: 10px;
                height: 8px;
                margin: 20px 0;
                overflow: hidden;
            }
            .progress-fill {
                background: linear-gradient(90deg, #4CAF50, #45a049);
                height: 100%;
                transition: width 0.5s ease;
            }
            .question-text {
                font-size: 1.2em;
                font-weight: 500;
                line-height: 1.5;
                margin: 20px 0;
                color: #2c3e50;
            }
            .score-buttons {
                display: flex;
                justify-content: center;
                gap: 15px;
                margin: 30px 0;
            }
            .score-btn {
                width: 50px;
                height: 50px;
                border-radius: 50%;
                border: 2px solid #ddd;
                background: white;
                cursor: pointer;
                transition: all 0.2s ease;
                display: flex;
                align-items: center;
                justify-content: center;
                font-weight: bold;
            }
            .score-btn:hover {
                transform: scale(1.1);
                border-color: #4CAF50;
            }
            .score-btn.selected {
                background: #4CAF50;
                color: white;
                border-color: #45a049;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
        
        # Questions data
        questions = [
            "We have a clear vision in writing that has been properly communicated and is shared by everyone in the company.",
            "Our core values are clear, and we are hiring, reviewing, rewarding, and firing around them.",
            "Our Core Focus (core business) is clear, and we keep our people, systems, and processes aligned and focused on it.",
            "Our 10-Year Target (big, long-range business goal) is clear, communicated regularly, and is shared by all.",
            "Our target market (definition of our ideal customer) is clear, and all of our marketing and sales efforts are focused on it.",
            "Our 3 Uniques (differentiators) are clear, and all of our marketing and sales efforts communicate them.",
            "We have a proven process for doing business with our customers. It has been named and visually illustrated, and all of our salespeople use it.",
            "All of the people in our organization are the 'right people' (they fit our culture and share our core values).",
            "Our Accountability Chart (organizational chart that includes roles/responsibilities) is clear, complete, and constantly updated.",
            "Everyone is in the 'right seat' (they 'get it, want it, and have the capacity to do their jobs well').",
            "Our leadership team is open and honest, and demonstrates a high level of trust.",
            "Everyone has Rocks (1 to 7 priorities per quarter) and is focused on them.",
            "Everyone is engaged in regular weekly meetings.",
            "All meetings are on the same day and at the same time each week, have the same agenda, start on time, and end on time.",
            "All teams clearly identify, discuss, and solve issues for the long-term greater good of the company.",
            "Our Core Processes are documented, simplified, and followed by all to consistently produce the results we want.",
            "We have systems for receiving regular feedback from customers and employees, so we always know their level of satisfaction.",
            "A Scorecard for tracking weekly metrics/measurables is in place.",
            "Everyone in the organization has at least one number they are accountable for keeping on track each week.",
            "We have a budget and are monitoring it regularly (e.g., monthly or quarterly).",
        ]

        # Modal header
        col1, col2 = st.columns([6, 1])
        with col1:
            st.markdown("### Organizational Checkup")
        with col2:
            if st.button("✕", key="close_checkup", help="Close"):
                st.session_state.show_checkup_modal = False
                st.session_state.current_question = 0
                st.session_state.checkup_completed = False
                st.rerun()

        # Check if we're showing summary or individual questions
        if not st.session_state.checkup_completed:
            current_q = st.session_state.current_question
            total_questions = len(questions)
            
            # Progress indicator
            progress = (current_q / total_questions) * 100
            st.markdown(f"**Question {current_q + 1} of {total_questions}**")
            st.markdown(f'<div class="progress-bar"><div class="progress-fill" style="width: {progress}%"></div></div>', 
                       unsafe_allow_html=True)
            
            # Current question card
            st.markdown('<div class="checkup-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="question-text">{questions[current_q]}</div>', unsafe_allow_html=True)
            
            # Score selection (1-5)
            st.markdown("**Rate from 1 (weak) to 5 (strong):**")
            current_answer = st.session_state.checkup_answers[current_q]
            
            # Create radio buttons for scoring
            col1, col2, col3, col4, col5 = st.columns(5)
            cols = [col1, col2, col3, col4, col5]
            
            for i, col in enumerate(cols, 1):
                with col:
                    if st.button(str(i), key=f"score_{current_q}_{i}", 
                               type="primary" if current_answer == i else "secondary"):
                        st.session_state.checkup_answers[current_q] = i
                        # Auto-advance to next question
                        if current_q < total_questions - 1:
                            st.session_state.current_question += 1
                        else:
                            st.session_state.checkup_completed = True
                        st.rerun()
            
            # Show current selection
            if current_answer > 0:
                st.success(f"Selected: {current_answer}")
            
            # Notes field
            note_value = st.session_state.checkup_notes[current_q]
            new_note = st.text_area("Notes (optional)", value=note_value, key=f"note_{current_q}")
            if new_note != note_value:
                st.session_state.checkup_notes[current_q] = new_note
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Navigation buttons
            col1, col2, col3 = st.columns([1, 2, 1])
            with col1:
                if current_q > 0:
                    if st.button("← Back", key="prev_question"):
                        st.session_state.current_question -= 1
                        st.rerun()
            with col3:
                if current_q < total_questions - 1:
                    if st.button("Next →", key="next_question", disabled=current_answer == 0):
                        st.session_state.current_question += 1
                        st.rerun()
                else:
                    if st.button("Finish", key="finish_checkup", disabled=current_answer == 0):
                        st.session_state.checkup_completed = True
                        st.rerun()
        
        else:
            # Summary screen
            st.markdown("## 🎉 Checkup Complete!")
            
            # Calculate scores
            answered = [a for a in st.session_state.checkup_answers if a in [1,2,3,4,5]]
            total_items = len(questions)
            weighted_sum = sum(st.session_state.checkup_answers)
            max_score = total_items * 5
            percentage = (weighted_sum / max_score) * 100 if total_items else 0
            average = weighted_sum / total_items if total_items else 0
            
            # Score display
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Overall Score", f"{percentage:0.1f}%")
            with col2:
                st.metric("Average Rating", f"{average:0.1f}/5")
            
            # Component breakdown
            component_map = {
                "Vision": [0,1,2,3,4,5,6],
                "People": [7,8,9,10],
                "Data": [17,18,19],
                "Issues": [14],
                "Process": [15,16],
                "Traction": [11,12,13],
            }
            
            st.markdown("### Component Breakdown")
            for comp, idxs in component_map.items():
                comp_sum = sum(st.session_state.checkup_answers[j] for j in idxs)
                comp_max = len(idxs) * 5
                comp_pct = (comp_sum / comp_max * 100) if comp_max else 0
                st.progress(comp_pct/100, text=f"{comp}: {comp_pct:0.0f}%")
            
            # Action buttons
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Start Over", key="restart_checkup"):
                    st.session_state.current_question = 0
                    st.session_state.checkup_completed = False
                    st.session_state.checkup_answers = [0] * 20
                    st.session_state.checkup_notes = [""] * 20
                    st.rerun()
            
            with col2:
                # Download CSV
                import io, csv
                buf = io.StringIO()
                writer = csv.writer(buf)
                writer.writerow(["Question #", "Question", "Score", "Notes"])
                for i, q in enumerate(questions):
                    writer.writerow([i+1, q, st.session_state.checkup_answers[i], st.session_state.checkup_notes[i]])
                writer.writerow([])
                writer.writerow(["Overall Score", f"{percentage:0.1f}%"])
                writer.writerow(["Average Rating", f"{average:0.1f}/5"])
                csv_bytes = buf.getvalue().encode('utf-8')
                st.download_button(
                    "Download Results",
                    data=csv_bytes,
                    file_name="organizational_checkup.csv",
                    mime="text/csv",
                    key="download_results",
                )
            
            with col3:
                if st.button("Close", key="close_summary"):
                    st.session_state.show_checkup_modal = False
                    st.session_state.current_question = 0
                    st.session_state.checkup_completed = False
                    st.rerun()