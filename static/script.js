let resultTimer = null;

document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("transactionForm");
    const resultDiv = document.getElementById("result");

    if (!form) {
        console.error("transactionForm not found");
        return;
    }

    form.addEventListener("submit", function (e) {
        e.preventDefault();

        const transactionData = {
            user_id: document.getElementById("user_id").value,
            amount: document.getElementById("amount").value,
            transaction_type: document.getElementById("tx_type").value,
            location: document.getElementById("location").value,
            device: document.getElementById("device").value,
            new_device: document.getElementById("new_device").value,
            timestamp: new Date().toISOString()
        };

        fetch("/make_transaction", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(transactionData)
        })
        .then(res => res.json())
        .then(data => {

            if (resultTimer) clearTimeout(resultTimer);

            // Base result
            resultDiv.innerHTML = `
                <b>Status:</b> ${data.status}<br>
                <b>Risk Score:</b> ${data.risk_score}<br>
                <b>Reasons:</b> ${data.reasons.join(", ")}
            `;

            // ---- STATUS HANDLING ----
            if (data.status === "ALLOWED") {
                resultDiv.style.color = "green";
            }

            else if (data.status === "BLOCKED") {
                resultDiv.style.color = "red";
            }

            else if (data.status === "WARNING") {
                resultDiv.style.color = "orange";

                // 🔐 VERIFICATION STEP
                setTimeout(() => {
                    const verified = confirm(
                        "⚠️ This transaction looks risky.\nPlease verify to continue."
                    );

                    if (verified) {
                        resultDiv.innerHTML +=
                            "<br><b>✔ Verification successful. Transaction approved.</b>";
                        resultDiv.style.color = "green";
                    } else {
                        resultDiv.innerHTML +=
                            "<br><b>✖ Verification failed. Transaction cancelled.</b>";
                        resultDiv.style.color = "red";
                    }
                }, 500);
            }

            resultDiv.style.display = "block";

            // Keep result visible
            resultTimer = setTimeout(() => {
                resultDiv.innerHTML = "";
            }, 20000); // 20 seconds
        })
        .catch(err => {
            console.error(err);
            resultDiv.innerText = "Error connecting to backend";
            resultDiv.style.color = "red";
        });
    });
});
