alert("JS ATUALIZADO CARREGADO COM SUCESSO!");

const API_URL = "http://127.0.0.1:8000/api/v1";

let gameId = null;
let currentTile = 0;
let currentRow = 0;
const maxRows = 6;
const wordLength = 5;
let isAnimating = false;

let boardState = [
    ["", "", "", "", ""],
    ["", "", "", "", ""],
    ["", "", "", "", ""],
    ["", "", "", "", ""],
    ["", "", "", "", ""],
    ["", "", "", "", ""]
];

async function initGame() {
    try {
        const response = await fetch(`${API_URL}/game/daily`, {
            method: "POST",
            headers: { "Content-Type": "application/json" }
        });

        if (!response.ok) {
            throw new Error("Não foi possível iniciar o desafio diário.");
        }

        const data = await response.json();
        gameId = data.game_id;
        console.log("Sessão de jogo carregada:", gameId);
    } catch (error) {
        console.error("Erro ao inicializar:", error);
        alert("Erro ao conectar com o servidor. Verifique se o FastAPI está rodando!");
    }
}

document.querySelectorAll(".key").forEach(button => {
    button.addEventListener("click", () => {
        const key = button.getAttribute("data-key");
        handleKeyPress(key);
    });
});

document.addEventListener("keydown", (e) => {
    const key = e.key.toLowerCase();

    if (key === "enter") {
        handleKeyPress("enter");
    } else if (key === "backspace") {
        handleKeyPress("backspace");
    } else if (/^[a-z]$/.test(key)) {
        handleKeyPress(key);
    }
});

function handleKeyPress(key) {
    if (currentRow >= maxRows || isAnimating) return;

    const cleanKey = key.toLowerCase();

    if (cleanKey === "enter") {
        submitGuess();
    } else if (cleanKey === "backspace") {
        deleteLetter();
    } else if (/^[a-z]$/.test(cleanKey)) {
        addLetter(cleanKey);
    }
}

function addLetter(letter) {
    if (currentTile < wordLength) {
        boardState[currentRow][currentTile] = letter;

        const rowElement = document.getElementById(`row-${currentRow}`);
        const tiles = rowElement.querySelectorAll(".tile");
        const tile = tiles[currentTile];

        tile.textContent = letter;
        tile.classList.add("active");
        tile.classList.add("bounce");

        setTimeout(() => tile.classList.remove("bounce"), 150);

        currentTile++;
    }
}

function deleteLetter() {
    if (currentTile > 0) {
        currentTile--;

        boardState[currentRow][currentTile] = "";

        const rowElement = document.getElementById(`row-${currentRow}`);
        const tiles = rowElement.querySelectorAll(".tile");
        const tile = tiles[currentTile];

        tile.textContent = "";
        tile.classList.remove("active");
        tile.classList.remove("bounce");
    }
}

async function submitGuess() {
    if (currentTile < wordLength) {
        const rowElement = document.getElementById(`row-${currentRow}`);
        rowElement.classList.add("shake");
        setTimeout(() => rowElement.classList.remove("shake"), 500);
        alert("A palavra precisa ter exatamente 5 letras!");
        return;
    }

    const guess = boardState[currentRow].join("");
    const rowToProcess = currentRow;

    isAnimating = true;

    try {
        console.log("Enviando palpite:", guess);
        const response = await fetch(`${API_URL}/game/${gameId}/guess`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ guess: guess })
        });

        const data = await response.json();
        console.log("Resposta recebida do Servidor:", data);

        if (!response.ok) {
            const rowElement = document.getElementById(`row-${rowToProcess}`);
            rowElement.classList.add("shake");
            setTimeout(() => rowElement.classList.remove("shake"), 500);
            alert(data.detail || "Erro ao processar palpite.");
            isAnimating = false;
            return;
        }

        const rowElement = document.getElementById(`row-${rowToProcess}`);
        const tiles = rowElement.querySelectorAll(".tile");

        // Mapeia a última tentativa dentro do array recebido do backend
        const lastAttempt = data.attempts[data.attempts.length - 1];
        const feedback = lastAttempt.feedback;

        currentTile = 0;

        const CASCADE_STEP = 150;
        const FLIP_DURATION = 500;
        const COLOR_SWAP_POINT = FLIP_DURATION / 2;

        tiles.forEach((tile, index) => {
            const cascadeDelay = index * CASCADE_STEP;

            // 1. Dispara o giro 3D
            setTimeout(() => {
                tile.classList.add("flip");
            }, cascadeDelay);

            // 2. Altera a classe no meio da virada (quando está em 90 graus)
            setTimeout(() => {
                const item = feedback[index];
                let statusRaw = "";

                // Valida se o feedback é um objeto estruturado {status: "..."} ou apenas string
                if (item && typeof item === "object" && item.status) {
                    statusRaw = item.status;
                } else if (typeof item === "string") {
                    statusRaw = item;
                }

                const letterFeedback = statusRaw.toUpperCase();
                console.log(`Posição ${index} interpretada como:`, letterFeedback);

                // Remove classes antigas por segurança antes de aplicar a nova
                tile.classList.remove("correct", "present", "absent");

                if (letterFeedback === "CORRECT" || letterFeedback === "VERDE") {
                    tile.classList.add("correct");
                } else if (
                    letterFeedback === "PLACE" ||
                    letterFeedback === "PRESENT" ||
                    letterFeedback === "MISPLACED" ||
                    letterFeedback === "AMARELO" ||
                    letterFeedback.includes("POSITION") // Pega "WRONG_POSITION" ou similares
                ) {
                    tile.classList.add("present");
                } else {
                    tile.classList.add("absent");
                }

                // Truque anti-cache de renderização da GPU do navegador
                void tile.offsetWidth;

            }, cascadeDelay + COLOR_SWAP_POINT);
        });

        const totalAnimationTime = (wordLength - 1) * CASCADE_STEP + FLIP_DURATION;

        setTimeout(() => {
            isAnimating = false;

            if (data.status === "WON") {
                alert("🎉 Incrível! Você venceu o desafio de hoje!");
                currentRow = maxRows;
            } else if (data.status === "LOST") {
                // Captura a palavra do backend. Usa um fallback caso o campo venha com nome diferente.
                const correctWord = data.target_word ? data.target_word.toUpperCase() : "Desconhecida";

                alert(`😢 Não foi dessa vez! A palavra correta era: ${correctWord}\nVolte amanhã para tentar novamente.`);
                currentRow = maxRows;
            } else {
                currentRow = rowToProcess + 1;
                currentTile = 0;
            }
        }, totalAnimationTime);

    } catch (error) {
        console.error("Erro interno no processamento:", error);
        alert("Erro ao conectar com o servidor.");
        isAnimating = false;
    }
}

initGame();