import numpy as np
import sounddevice as sd
import math
import matplotlib.pyplot as plt
from scipy import signal
from scipy.interpolate import interp1d

SAMPLE_RATE = 44100
AUDIO_LENGTH = 0
AUDIO_WAVE = []
def bezier_curve(points, resolution=10000):
    final_point_index = len(points) - 1

    x = np.linspace(0, 1, resolution)

    curve = np.zeros((resolution, 2))

    for v in range(len(points)): # Iterate through Bernstein
        bi_coeff = math.factorial(final_point_index)/(math.factorial(v) * math.factorial(final_point_index - v)) # Binomial coefficitaent
        b = (bi_coeff * (1-x)**(final_point_index-v) * (x)**v) # Bernstein Formula
        curve += (b)[:, None] * points[v] # Making b Vertical for broadcasting and then multiplying with the control point creates Resolution X 2 size matrix

    return interp1d(curve[:, 0], curve[:, 1], kind="cubic") # cubic spline interpolation to turn our curve into a function

def play_waveform(wave, frequency, duration):
    global AUDIO_LENGTH
    AUDIO_LENGTH += duration
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False) # Array of Time over duration
    phase = (t * frequency) % 1 # makes the t a ramp function so that it's values are always between 0 and 1 repeating.
    audio_wave = np.asarray(wave(phase), dtype=float) # initial 0 to 1 wave converted to full wave over duration
    
    max_amplitude = np.max(np.abs(audio_wave)) # Gets the peak of the wave
    if max_amplitude > 0:
        audio_wave = audio_wave / max_amplitude # Normalizes the audio to prevent quiet or clipping loud audio

    sd.play(audio_wave, SAMPLE_RATE) # Plays the audio
    sd.wait() 
    
    return audio_wave # return audio wave for analyis

def take_on_me(wave):
    global AUDIO_WAVE
    AUDIO_WAVE = np.append(AUDIO_WAVE, play_waveform(wave, frequency=220, duration=2.5))
    AUDIO_WAVE = np.append(AUDIO_WAVE, play_waveform(wave, frequency=330, duration=2))
    AUDIO_WAVE = np.append(AUDIO_WAVE, play_waveform(wave, frequency=370, duration=2))
    sd.stop()

points = [
    (0, 0),
    (0.1, 0),
    (0.15, 2),
    (0.2, 5),
    (0.3, -20),
    (0.5, 0),
    (0.6, 0),
    (0.7, 20),
    (0.8, 0),
    (0.9, 0),
    (1, 0)
]




x = np.linspace(0, 1, 1000)

sin = lambda x: np.sin(2*np.pi*x)
saw = lambda x: signal.sawtooth(2*np.pi*x)
square = lambda x: signal.square(2*np.pi*x)
triangle = lambda x: signal.sawtooth(2 * np.pi * x, width=0.5)

answer = int(input("What kind of waveform do you want?\n1) Bezier Custom\n2) Sine Wave\n3) Sawtooth Wave\n4) Square Wave\n5) Triangle Wave\nAnswer: "))
if answer == 2:
    take_on_me(sin)
    y = sin(x)
elif answer == 3:
    take_on_me(saw)
    y = saw(x)
elif answer == 4:
    take_on_me(square)
    y = square(x)
elif answer == 5:
    take_on_me(triangle)
    y = triangle(x)
else:
    num_control = int(input("How many control nodes do You want?: "))
    if num_control > 0:
        points = np.array([[0, 0], [1, 0]])
        for i in range(num_control):
            unacceptable_answer = True
            while unacceptable_answer == True:
                new_point = np.fromstring(input(f"Point {i}, Enter Coordinates (\"x, y\" form): "), dtype=float, sep=',')
                unacceptable_answer = False
                if new_point[0] >= 1 or new_point[0] <= 0:
                    print("You've gone beyond the x bounds, all x values must be between 0 and 1")
                    unacceptable_answer = True
            points = np.append(points, [new_point], axis=0)
        points = points[points[:, 0].argsort()]
        f = bezier_curve(points)
        take_on_me(f)
        y=f(x)
    else:
        points = sorted(points, key=lambda x: x[0])
        f = bezier_curve(points)
        take_on_me(f)
        y = f(x)
    
        

    

t = np.arange(len(AUDIO_WAVE)) / SAMPLE_RATE

fig, axes = plt.subplots(1, 2)

axes[0].plot(x, y)
axes[0].scatter([p[0] for p in points], [p[1] for p in points], color="red")
axes[1].specgram(AUDIO_WAVE, NFFT=2048, Fs=SAMPLE_RATE, noverlap=1800, cmap='viridis', scale='dB')
axes[1].set_ylim(0, 1000)


plt.show()