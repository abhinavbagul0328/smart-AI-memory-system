import os
import random

def generate_sample_text(output_path, size_mb=1):
    themes = {
        "space": [
            "The vast expanse of the cosmos contains billions of galaxies.",
            "Astronauts train for years to prepare for the harsh environment of zero gravity.",
            "Mars rovers have discovered evidence that liquid water once flowed on the red planet.",
            "Supernovas are massive explosions that occur at the end of a star's life cycle.",
            "Black holes have such strong gravitational pull that not even light can escape."
        ],
        "technology": [
            "Artificial intelligence is rapidly transforming how we process large datasets.",
            "Quantum computing relies on qubits, which can exist in multiple states simultaneously.",
            "Cloud infrastructure allows companies to scale their applications dynamically.",
            "Cybersecurity experts constantly monitor networks for suspicious activity and vulnerabilities.",
            "Blockchain technology provides a decentralized ledger for secure transactions."
        ],
        "biology": [
            "DNA contains the genetic instructions necessary for the development of all living organisms.",
            "Photosynthesis is the process by which plants convert sunlight into chemical energy.",
            "The human immune system uses antibodies to neutralize foreign pathogens.",
            "Evolution through natural selection is a fundamental principle of modern biology.",
            "Cellular division, or mitosis, is essential for growth and tissue repair."
        ]
    }
    
    target_bytes = size_mb * 1024 * 1024
    current_bytes = 0
    
    with open(output_path, 'w') as f:
        while current_bytes < target_bytes:
            # Pick a random theme for a paragraph
            theme = random.choice(list(themes.keys()))
            
            # Generate a paragraph with 5-10 sentences from that theme
            paragraph_sentences = [random.choice(themes[theme]) for _ in range(random.randint(5, 10))]
            paragraph = " ".join(paragraph_sentences) + "\n\n"
            
            f.write(paragraph)
            current_bytes += len(paragraph.encode('utf-8'))

if __name__ == "__main__":
    output_path = os.path.join(os.path.dirname(__file__), 'sample_text.txt')
    generate_sample_text(output_path, size_mb=1)
    print(f"Generated 1MB sample text at {output_path}")
