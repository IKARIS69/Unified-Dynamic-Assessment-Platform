document.addEventListener("DOMContentLoaded", function () {

    let mediaRecorder = null;
    let recordedChunks = [];
    let stream = null;
    let countdownInterval = null;

    const preview = document.getElementById("preview");

    const sessionId =
        document.getElementById("session_id").value;

    const questionIndexInput =
        document.getElementById("question_index");

    const timer =
        document.getElementById("timer");

    const status =
        document.getElementById("status");

    const progressFill =
        document.getElementById("progress-fill");

    const progressText =
        document.getElementById("progress-text");

    const completedCount =
        document.getElementById("completed-count");

    const liveScore =
        document.getElementById("live-score");

    const liveStatus =
        document.getElementById("live-status");

    const TOTAL_QUESTIONS = 5;


    // =========================================
    // INITIAL PROGRESS
    // =========================================

    const initialProgress =

        ((parseInt(questionIndexInput.value) + 1)

            / TOTAL_QUESTIONS) * 100;

    if (progressFill) {

        progressFill.style.width =
            initialProgress + "%";

    }


    // =========================================
    // START RECORDING
    // =========================================

    window.startRecording = async function () {

        try {

            if (
                mediaRecorder &&
                mediaRecorder.state === "recording"
            ) {
                return;
            }

            recordedChunks = [];

            status.innerHTML =
                "🎥 Recording started...";

            stream =
                await navigator.mediaDevices.getUserMedia({

                    video: true,

                    audio: true

                });

            preview.srcObject = stream;

            mediaRecorder = new MediaRecorder(stream);

            mediaRecorder.ondataavailable = function (event) {

                if (event.data.size > 0) {

                    recordedChunks.push(event.data);

                }

            };

            mediaRecorder.start();

            // =========================================
            // TIMER
            // =========================================

            let seconds = 60;

            timer.innerText =
                "Time left: 60 seconds";

            countdownInterval = setInterval(() => {

                seconds--;

                timer.innerText =
                    "Time left: " + seconds + " seconds";

                if (seconds <= 0) {

                    clearInterval(countdownInterval);

                    stopRecording();

                }

            }, 1000);

        }

        catch (error) {

            console.error(error);

            status.innerHTML =
                "❌ Camera or microphone access denied.";

        }
    };


    // =========================================
    // STOP RECORDING
    // =========================================

    window.stopRecording = function () {

        if (
            !mediaRecorder ||
            mediaRecorder.state !== "recording"
        ) {
            return;
        }

        clearInterval(countdownInterval);

        timer.innerText =
            "Processing answer...";

        status.innerHTML =
            "🤖 Evaluating your response...";

        mediaRecorder.stop();

        mediaRecorder.onstop = async function () {

            try {

                // =========================================
                // STOP WEBCAM
                // =========================================

                if (stream) {

                    stream.getTracks().forEach(track => {

                        track.stop();

                    });

                }

                // =========================================
                // CREATE VIDEO BLOB
                // =========================================

                const blob = new Blob(
                    recordedChunks,
                    {
                        type: "video/webm"
                    }
                );

                // =========================================
                // FORM DATA
                // =========================================

                const formData = new FormData();

                formData.append("audio", blob);

                formData.append(

                    "question",

                    document.getElementById("question").innerText

                );

                formData.append(

                    "question_index",

                    questionIndexInput.value

                );

                // =========================================
                // API REQUEST
                // =========================================

                const response = await fetch(

                    `/interview/upload/${sessionId}/`,

                    {

                        method: "POST",

                        headers: {

                            "X-CSRFToken":
                                getCookie("csrftoken")

                        },

                        body: formData

                    }
                );

                const data = await response.json();


                // =========================================
                // CLEAR STATUS
                // =========================================

                status.innerHTML = "";


                // =========================================
                // UPDATE DASHBOARD CARDS
                // =========================================

                if (completedCount) {

                    completedCount.innerText =
                        data.next_index;

                }

                if (liveScore) {

                    liveScore.innerText =
                        data.score;

                }


                // =========================================
                // INTERVIEW COMPLETED
                // =========================================

                if (data.complete === true) {

                    timer.innerText = "";

                    if (progressFill) {

                        progressFill.style.width =
                            "100%";

                    }

                    if (progressText) {

                        progressText.innerText =
                            "Interview Completed";

                    }

                    if (liveStatus) {

                        liveStatus.innerText =
                            "Completed";

                    }

                    status.innerHTML =

                        "✅ Interview completed successfully.<br><br>" +

                        "Calculating final score and rankings...";

                    // disable buttons
                    const buttons =
                        document.querySelectorAll("button");

                    buttons.forEach(btn => {

                        btn.disabled = true;

                    });

                    // =========================================
                    // REDIRECT TO THANK YOU PAGE
                    // =========================================

                    setTimeout(() => {

                        window.location.href =
                            "/interview/thank-you/";

                    }, 3000);

                    return;
                }


                // =========================================
                // UPDATE QUESTION
                // =========================================

                document.getElementById("question").innerText =

                    data.next_question;

                questionIndexInput.value =

                    data.next_index;


                // =========================================
                // QUESTION COUNTER
                // =========================================

                const currentQuestion =

                    parseInt(data.next_index) + 1;

                if (progressText) {

                    progressText.innerText =

                        "Question " +

                        currentQuestion +

                        " / " +

                        TOTAL_QUESTIONS;

                }


                // =========================================
                // PROGRESS BAR
                // =========================================

                const progressPercent =

                    ((parseInt(data.next_index) + 1)

                        / TOTAL_QUESTIONS) * 100;

                if (progressFill) {

                    progressFill.style.width =

                        progressPercent + "%";

                }


                // =========================================
                // STATUS CARD
                // =========================================

                if (liveStatus) {

                    liveStatus.innerText =
                        "Running";

                }


                // =========================================
                // RESET
                // =========================================

                mediaRecorder = null;

                timer.innerText = "";


                // =========================================
                // AUTO START NEXT QUESTION
                // =========================================

                setTimeout(() => {

                    startRecording();

                }, 5000);

            }

            catch (error) {

                console.error(error);

                status.innerHTML =

                    "❌ Error processing interview response.";

            }

        };
    };


    // =========================================
    // CSRF TOKEN
    // =========================================

    function getCookie(name) {

        let cookieValue = null;

        if (document.cookie) {

            const cookies =
                document.cookie.split(";");

            for (let cookie of cookies) {

                cookie = cookie.trim();

                if (
                    cookie.startsWith(name + "=")
                ) {

                    cookieValue =
                        decodeURIComponent(

                            cookie.substring(
                                name.length + 1
                            )

                        );

                }
            }
        }

        return cookieValue;
    }

});