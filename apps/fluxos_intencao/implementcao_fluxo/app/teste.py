from transformers import pipeline

classifier = pipeline("text-classification", model="everfelps/Intention-classifier-Artefato-SPR2")

res = classifier("Quero saber meu saldo")
print(res)