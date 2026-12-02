const botaoMenu = document.querySelector(".menu");
const navegacao = document.querySelector("#navegacao");
const telaMenor = window.matchMedia("(max-width: 800px)");

function ajustarMenu() {
    botaoMenu.hidden = !telaMenor.matches;
    navegacao.hidden = telaMenor.matches;
    botaoMenu.setAttribute("aria-expanded", "false");
}

botaoMenu.addEventListener("click", function () {
    navegacao.hidden = !navegacao.hidden;
    botaoMenu.setAttribute("aria-expanded", String(!navegacao.hidden));
});

telaMenor.addEventListener("change", ajustarMenu);
ajustarMenu();

for (const campo of document.querySelectorAll("input.placa")) {
    campo.addEventListener("change", function () {
        campo.value = campo.value.trim().toUpperCase();
    });
}
