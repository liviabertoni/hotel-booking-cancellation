.PHONY: setup data train notebooks test all

setup:
	pip install -r requirements.txt
	pip install -e .

data:
	python -m hotel_cancellation.dataset

train: data
	python -m hotel_cancellation.train

notebooks: train
	jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb

test:
	pytest

all: notebooks test
