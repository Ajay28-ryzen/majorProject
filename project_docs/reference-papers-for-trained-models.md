# Reference papers that match Ajay's trained models (verified list, 22 Nov 2026)

Purpose: the reference list and literature-review rows for the report and slides. These REPLACE the three Phase 1 slide papers (Kalaivanan 2025, Pfyffer 2025, Moutsis 2023); Ajay asked to drop those. Every entry below had its page opened during research unless marked "CHECK". Full comparison report: "Vitals reader vs reference papers.md" (sent to Ajay 22 Nov 2026).

## How the papers map to the system
| Part of Ajay's system | Cite |
|---|---|
| Whole idea (camera reads bedside monitor) | [1], [2], [3], [4], [5] |
| Model A and Model B (YOLOv8n / YOLOv8s, Ultralytics) | [6], [7], [8] |
| Model C (EasyOCR = CRAFT detector + CRNN reader) | [9], [10], [11] |
| Better OCR options (future work) | [12], [13] |
| Pi does motion, laptop GPU runs models over Wi-Fi | [14], [15], [16], [17] |
| Alert rules on the read vitals | [18] |
| Sending readings to a hospital system / dashboard | [19] |
| Hospital service-robot background | [20] |
| Planned bed-status / fall classifier | [21] |

## Reference list (IEEE style)

### Reading vitals from monitor screens
[1] V. Chau, K. Le Dinh Van, H. Huynh Ngoc, B. Nguyen Thien, H. Nguyen Thien, V. Nguyen Quang, P. Vo Hong, Y. Lam Minh, K. Pham Tieu, T. Nguyen Thi Diem, L. Thwaites, and H. Ho Bich, "A hierarchical computer vision pipeline for physiological data extraction from bedside monitors," arXiv:2511.23355, Nov. 2025. https://arxiv.org/abs/2511.23355 (preprint, not peer reviewed)
- What it does: YOLOv11n-seg finds the monitor, homography warps it to a 640x480 front view, YOLOv11s finds 8 vital fields, PP-OCRv5 Mobile reads them, then regex fixes and physiological range checks. Trained on Roboflow "Cloudphysician part 1" (~2,000 screen, ~2,400 vital images); tested on 2,098 phone photos from one Vietnamese hospital. Monitor mAP50-95 99.5%, vital-field mAP50 0.993 / mAP50-95 91.5%, OCR 99.08% (11,892/12,002 fields; per vital 98.1-99.6%), 81.8 ms/frame GPU, 392.7 ms CPU.
- Relation: the closest match and main benchmark. Same 3-stage design and same data family. Differences: they straighten the screen and use PaddleOCR; Ajay adds multi-frame voting, reject-instead-of-guess, CCTV-style degradation, per-hospital tests, and a robot.
- Lit-review row: YOLOv11-seg + homography, YOLOv11s fields, PP-OCRv5, range gating | 99.08% field accuracy, 82 ms/frame | Handheld phone photos, one hospital, no robot, no temporal voting | Direct benchmark for Models A, B, C.

[2] C. Boonnag, W. Saengmolee, N. Seesawad, A. Chinkamol, S. Rattanasomrerk, K. Veerakanjana, K. Thanontip, W. Limpornchitwilai, P. Ittichaiwong, and T. Wilaiprasitporn, "PACMAN: A framework for pulse oximeter digit detection and reading in a low-resource setting," arXiv:2212.04964, Dec. 2022. https://arxiv.org/abs/2212.04964
- What it does: YOLOv5 digit detection on 1,012 phone photos of pulse oximeters (mAP50 0.967-0.969); with orientation search and clustering, 81.0-89.5% reading accuracy. Tesseract scored 0%, Google Vision 23.5-27.5%. Used by ten Thai hospitals during COVID-19.
- Relation: shows generic OCR fails on medical displays; supports Ajay's digit allowlist, resizing and plausibility rules.
- Lit-review row: YOLOv5 digits + orientation + clustering | 81-89.5% reading; Tesseract 0% | One small device, user-held phone | Justifies constrained OCR.

[3] L. P. Moreira, "Automated medical device display reading using deep learning object detection," arXiv:2210.01325, Oct. 2022. https://arxiv.org/abs/2210.01325
- What it does: treats each seven-segment digit as an object; EfficientDet-lite1 on 487 photos of glucometers and BP monitors: precision 1.000, recall 0.993, AP50 0.995; 5.8 MB, ~49 ms on a phone CPU.
- Relation: alternative to OCR for Model C (digit detector), small enough for a Pi.
- Lit-review row: digit-level detection, EfficientDet-lite | ~100% on test set, 49 ms mobile | Tiny dataset, close-up photos | Lightweight Model C option.

[4] Y. Zhao, Y. Cao, Z. Shen, J. Du, Y. Xu, L. Cui, and C. Leung, "An efficient interaction human-AI synergy system bridging visual awareness and large language model for intensive care units," arXiv:2512.09473, Dec. 2025. https://arxiv.org/abs/2512.09473
- What it does: Raspberry Pi 4 + pan-tilt camera (MG90S servos) at the bedside finds the monitor with YOLOv5 and reads numbers with CRNN; a cloud LLM answers clinicians' questions. Design paper: no accuracy or latency reported.
- Relation: nearly the same hardware as Ajay's mast camera (Pi 4, MG90S pan-tilt, YOLO + CRNN) but fixed per bed and unevaluated. Ajay's robot is mobile and has measured results.
- Lit-review row: Pi 4 pan-tilt, YOLOv5 + CRNN, cloud LLM | Architecture only | No evaluation, one device per bed | Supports pan-tilt camera and edge/cloud split.

[5] A. Rampuria, Khare, Soni, and Dogra, "Extracting vitals from ICU monitor images: An insight from analysis of 10K patient data," in Pattern Recognition (ICPR 2024), LNCS, Springer, 2024, pp. 455-471, doi: 10.1007/978-3-031-78198-8_30. CHECK: paywalled; full author initials and numbers not verified (reported elsewhere as SpO2 67.48%, MAP 65.27%). Grey literature to mention alongside: Cloudphysician "Vital Extraction Challenge", Inter IIT Tech Meet 11.0 (2023), dataset source of Ajay's Cloudphysician frames: https://morancium.github.io/vital-extraction-challenge.html and https://github.com/COPS-IITBHU/Vital-Extraction-Challenge

### Detection models (Model A and Model B)
[6] J. Redmon, S. Divvala, R. Girshick, and A. Farhadi, "You only look once: Unified, real-time object detection," in Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR), 2016, pp. 779-788, doi: 10.1109/CVPR.2016.91.
- Origin of the YOLO family (single-pass detection, 45 fps base / 155 fps Fast YOLO).

[7] G. Jocher, J. Qiu, and A. Chaurasia, "Ultralytics YOLO," version 8.0.0, software, Jan. 2023. [Online]. Available: https://github.com/ultralytics/ultralytics (AGPL-3.0). There is no YOLOv8 paper; cite the software. Ajay trained with Ultralytics 8.4.215.

[8] J. Terven, D.-M. Córdova-Esparza, and J.-A. Romero-González, "A comprehensive review of YOLO architectures in computer vision: From YOLOv1 to YOLOv8 and YOLO-NAS," Mach. Learn. Knowl. Extr., vol. 5, no. 4, pp. 1680-1716, 2023, doi: 10.3390/make5040083.
- Peer-reviewed description of YOLOv8 (anchor-free head, C2f, losses) and of mAP50 / mAP50-95; use it in the method and results chapters.

### OCR (Model C) and alternatives
[9] Y. Baek, B. Lee, D. Han, S. Yun, and H. Lee, "Character region awareness for text detection," in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2019, pp. 9365-9374. (CRAFT, the text finder inside EasyOCR; VGG16-BN U-Net; H-mean 86.9 ICDAR2015.)

[10] B. Shi, X. Bai, and C. Yao, "An end-to-end trainable neural network for image-based sequence recognition and its application to scene text recognition," IEEE Trans. Pattern Anal. Mach. Intell., vol. 39, no. 11, pp. 2298-2304, Nov. 2017, doi: 10.1109/TPAMI.2016.2646371. (CRNN: CNN + BiLSTM + CTC, the design of EasyOCR's reader.)

[11] JaidedAI, "EasyOCR," GitHub repository, v1.7.2. [Online]. Available: https://github.com/JaidedAI/EasyOCR. CHECK: repo page not re-opened during research; confirm wording before citing.

[12] Y. Du, C. Li, R. Guo, X. Yin, W. Liu, J. Zhou, Y. Bai, Z. Yu, Y. Yang, Q. Dang, and H. Wang, "PP-OCR: A practical ultra lightweight OCR system," arXiv:2009.09941, Sep. 2020. (PaddleOCR; 2.8 MB alphanumeric model; its successor PP-OCRv5 gave 99.08% in [1]; Inter IIT teams found PaddleOCR beat EasyOCR and Tesseract.)

[13] D. Bautista and R. Atienza, "Scene text recognition with permuted autoregressive sequence models," in Proc. Eur. Conf. Comput. Vis. (ECCV), 2022, doi: 10.1007/978-3-031-19815-1_11. (PARSeq: 91.9% avg accuracy trained on synthetic data, 96.0% on real; chosen by the Inter IIT gold team.) CHECK page numbers.

### Pi + laptop offloading and embedded inference
[14] B. Kehoe, S. Patil, P. Abbeel, and K. Goldberg, "A survey of research on cloud robotics and automation," IEEE Trans. Autom. Sci. Eng., vol. 12, no. 2, pp. 398-409, Apr. 2015, doi: 10.1109/TASE.2014.2376492. (Classic basis for moving heavy compute off the robot.)

[15] K. Chen, Y. Liang, N. Jha, J. Ichnowski, M. Danielczuk, J. Gonzalez, J. Kubiatowicz, and K. Goldberg, "FogROS: An adaptive framework for automating fog robotics deployment," in Proc. IEEE Int. Conf. Autom. Sci. Eng. (CASE), 2021, arXiv:2108.11355. (Speed-ups 2.6x SLAM, 6.0x GPU grasp planning, 34.2x motion planning, at +0.5-1.2 s latency.) CHECK venue.

[16] J. Ichnowski, K. Chen, K. Dharmarajan, S. Adebola, M. Danielczuk, V. Mayoral-Vilches, N. Jha, H. Zhan, E. LLontop, D. Xu, C. Buscaron, J. Kubiatowicz, I. Stoica, J. Gonzalez, and K. Goldberg, "FogROS2: An adaptive platform for cloud and fog robotics using ROS 2," arXiv:2205.09778, 2022 (published at IEEE ICRA 2023; CHECK). (Compressed video streaming: up to 97% lower round-trip latency.)

[17] D. K. Alqahtani, A. Cheema, and A. N. Toosi, "Benchmarking deep learning models for object detection on edge computing devices," arXiv:2409.16808, Sep. 2024. (YOLOv8 n/s/m on Raspberry Pi 3/4/5, Coral TPU, Jetson Orin Nano: latency, energy, mAP. Supports why YOLOv8s at 800-960 px is too slow on a bare Pi 4.)

### Alerts, reporting, background, planned classifier
[18] M. A. F. Pimentel, O. C. Redfern, S. Gerry, G. S. Collins, J. Malycha, D. Prytherch, P. E. Schmidt, G. B. Smith, and P. J. Watkinson, "A comparison of the ability of the National Early Warning Score and the National Early Warning Score 2 to identify patients at risk of in-hospital mortality: A multi-centre database study," Resuscitation, vol. 134, pp. 147-156, Jan. 2019, doi: 10.1016/j.resuscitation.2018.09.026. (251,266 admissions; NEWS/NEWS2 AUROC 0.84-0.91. NEWS2 uses HR, systolic BP, RESP, SpO2 plus temperature, consciousness, oxygen; the robot can compute a partial score from the 4 vitals it reads.)

[19] M. Ayaz, M. F. Pasha, M. Y. Alzahrani, R. Budiarto, and D. Stiawan, "The Fast Health Interoperability Resources (FHIR) standard: Systematic literature review of implementations, applications, challenges and opportunities," JMIR Med. Inform., vol. 9, no. 7, e21929, Jul. 2021, doi: 10.2196/21929. (Basis for sending readings as FHIR Observations to a dashboard.)

[20] J. Holland, L. Kingston, C. McCarthy, E. Armstrong, P. O'Dwyer, F. Merz, and M. McConnell, "Service robots in the healthcare sector," Robotics, vol. 10, no. 1, art. 47, Mar. 2021, doi: 10.3390/robotics10010047. (Review: disinfection, logistics, remote patient monitoring.)

[21] E. Alam, A. Sufian, P. Dutta, and M. Leo, "Vision-based human fall detection systems using deep learning: A review," arXiv:2207.10952, Jul. 2022. (Methods and datasets incl. FPDS, 2,062 images from a robot-mounted camera; for the planned bed-status classifier.) CHECK published journal version.

## Research gap Ajay can claim
In the papers reviewed, no system reads the existing bedside monitor automatically from a mobile patrol robot. [1] uses handheld phone photos, [4] a fixed bedside Pi camera, and the other robot work uses wearables or detects falls only. Say "in the literature reviewed", not "first ever".

## Before submitting
- Open [5], [11], [13], [15], [16], [21] and fill the fields marked CHECK.
- Keep numbers exactly as written above; [1] is a preprint, so label it as such.
