***This file should not be changed by AI this is my learning documentation. Hand touch only.***

# CNN - not the news channel 

## What I knew before I started
What i understand today is very high level, we have training data that is used to train models on. This is prelabled and often hard to find in many real world scenarios.
In traditional neural nets you use backpropogation to learn weights for layers? I believe this is what is known as (parameters of a model?, bigger models have more weights?).
We use partial derivatives as a part of a training loop to go back and forth to tune weights till we minimize a loss function. Partial derivatives are used to understand how much changing a weight will move the end result and in what direction.
For images we start with feature extraction and then plumb it into flat list of feature maps that are used to then do either regression models, classification models, etc...
Convolutions pertains to the aspect of using filters on patches of an image to extract features. Filters are learned during training process.


## Learnings

### Perceptron and Neurons
Simplest artificial neuron. One unit that can take a list of numbers called inputs, and produces binary outputs.
A perceptron's activation function is the one that is used to transform the outpu
Side note: The activation function when it's linear can only solve linear problems, for non linear problems RELU or sigmoid is needed.
A neuron takes x1...xn and the goal of training is to find w1.....wn, and b. Such that we can find a w.x + b that defined a hyperplane. When we combine many hyperplanes the idea is that we should be able to estimate non-linear relations similar to estimating a circle with many small lines
The activation function is what "blends" the layers of neurons together without stacking them into one hyperplane.

### Limitations of a single neuron
