pragma circom 2.1.6;

template Cuadrado() {
    signal input x;
    signal output y;
    y <== x * x;
}

component main = Cuadrado();

/* INPUT = { "x": "3" } */
